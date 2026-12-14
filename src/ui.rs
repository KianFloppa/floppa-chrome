use crate::boosts::{self, Boost, Cat, Status};
use crate::chrome::{self, Backup, FirstScan, Settings};
use crate::update;
use eframe::egui::{self, Color32, RichText};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

const ACCENT: Color32 = Color32::from_rgb(0, 220, 90);
const RED: Color32 = Color32::from_rgb(230, 80, 70);
const AMBER: Color32 = Color32::from_rgb(235, 180, 60);
const BLUE: Color32 = Color32::from_rgb(120, 200, 255);
const GREY: Color32 = Color32::from_gray(150);
const UPDATE_EVERY: Duration = Duration::from_secs(30 * 60);

pub struct App {
    list: &'static [Boost],
    state: Vec<Status>,
    backup: Backup,
    first: FirstScan,
    settings: Settings,
    errors: std::collections::HashMap<&'static str, String>,
    status: Option<(String, bool, Instant)>,
    confirm_undo: bool,
    changed: bool,
    ubol: bool,
    chrome_found: bool,
    /// values Floppa Boost also switched
    fb: Vec<String>,
    upd: Arc<Mutex<update::State>>,
    upd_ready_at: Option<Instant>,
    /// when the last automatic update check started
    last_check: Instant,
    /// shown once after the app updated itself
    whats_new: bool,
}

impl App {
    pub fn new(cc: &eframe::CreationContext<'_>) -> Self {
        let mut v = egui::Visuals::dark();
        v.selection.bg_fill = Color32::from_rgb(0, 120, 50);
        cc.egui_ctx.set_visuals(v);
        let list = boosts::all();
        let backup = Backup::load();
        let first = FirstScan::load_or_record(list, &backup);
        let settings = Settings::load();
        let upd = Arc::new(Mutex::new(if settings.auto_update { update::State::Checking } else { update::State::Manual }));
        let mut app = Self {
            list,
            state: vec![],
            backup,
            first,
            settings,
            errors: Default::default(),
            status: None,
            confirm_undo: false,
            changed: false,
            ubol: false,
            chrome_found: chrome::chrome_exe().is_some(),
            fb: Vec::new(),
            upd,
            upd_ready_at: None,
            last_check: Instant::now(),
            whats_new: std::env::args().any(|a| a == "--after-update"),
        };
        app.refresh();
        if app.settings.auto_update {
            app.check_update(&cc.egui_ctx);
        }
        app
    }

    fn refresh(&mut self) {
        self.state = self.list.iter().map(chrome::status).collect();
        self.ubol = chrome::ubol_installed();
        self.fb = chrome::floppa_boost_values();
    }

    fn check_update(&mut self, ctx: &egui::Context) {
        self.last_check = Instant::now();
        let st = self.upd.clone();
        let c = ctx.clone();
        *st.lock().unwrap() = update::State::Checking;
        std::thread::spawn(move || {
            let r = match update::check() {
                Ok(None) => update::State::UpToDate,
                Ok(Some(info)) => {
                    *st.lock().unwrap() = update::State::Downloading(info.version.clone());
                    c.request_repaint();
                    match update::download_and_swap(&info) {
                        Ok(()) => update::State::Ready(info.version),
                        Err(e) => update::State::Failed(e),
                    }
                }
                Err(e) => update::State::Failed(e),
            };
            *st.lock().unwrap() = r;
            c.request_repaint();
        });
    }

    fn say(&mut self, msg: impl Into<String>, ok: bool) {
        self.status = Some((msg.into(), ok, Instant::now()));
    }

    fn set(&mut self, i: usize, on: bool) -> bool {
        let b = &self.list[i];
        let r = if on { chrome::apply(b, &mut self.backup) } else { chrome::revert(b, &mut self.backup) };
        match r {
            Ok(()) => {
                self.errors.remove(b.id);
                self.changed = true;
                true
            }
            Err(e) => {
                self.errors.insert(b.id, e);
                false
            }
        }
    }

    fn apply_many(&mut self, only_recommended: bool) {
        let mut n = 0;
        let mut fails = 0;
        for i in 0..self.list.len() {
            let b = &self.list[i];
            // "Not recommended" boosts are only ever switched on one by one
            if (only_recommended && !b.recommended) || boosts::not_recommended(b.id) || self.state[i] == Status::On {
                continue;
            }
            if self.set(i, true) {
                n += 1;
            } else {
                fails += 1;
            }
        }
        self.refresh();
        if fails > 0 {
            self.say(format!("{n} switched on, {fails} failed (see the red text below)."), false);
        } else if n == 0 {
            self.say("Everything in this set is already on.", true);
        } else {
            self.say(format!("Done: {n} switched on. Your old settings are backed up."), true);
        }
    }

    fn header(&mut self, ui: &mut egui::Ui, ctx: &egui::Context) {
        ui.horizontal(|ui| {
            ui.heading(RichText::new("Floppa Chrome").color(ACCENT).strong());
            ui.label(RichText::new(format!("v{}", crate::VERSION)).color(GREY));
        });
        ui.label("Makes Google Chrome more private and faster using Chrome's own settings. Everything can be undone.");
        ui.label(RichText::new("Keeps working: Google sync, Netflix and Spotify, Claude in Chrome and all your extensions.").color(BLUE));
        if !self.chrome_found {
            ui.label(RichText::new("Google Chrome was not found on this PC. The settings still get saved and apply once Chrome is installed.").color(AMBER));
        }
        ui.add_space(6.0);
        let on = self.state.iter().filter(|s| **s == Status::On).count();
        let rec_total = self.list.iter().filter(|b| b.recommended).count();
        let rec_on = self.list.iter().zip(&self.state).filter(|(b, s)| b.recommended && **s == Status::On).count();
        egui::Frame::group(ui.style()).show(ui, |ui| {
            ui.set_width(ui.available_width());
            ui.horizontal(|ui| {
                ui.label(RichText::new(format!("{on} of {} on", self.list.len())).strong().size(18.0));
                ui.label(RichText::new(format!("(recommended: {rec_on} of {rec_total})")).color(GREY));
            });
            ui.horizontal_wrapped(|ui| {
                if ui.button(RichText::new("Apply recommended").strong()).clicked() {
                    self.apply_many(true);
                }
                if ui.button("Turn on all").on_hover_text("Everything except the switches marked \"Not recommended\"").clicked() {
                    self.apply_many(false);
                }
                if !self.backup.orig.is_empty() {
                    if self.confirm_undo {
                        ui.label(RichText::new("Put back every setting from before Floppa Chrome?").color(AMBER));
                        if ui.button(RichText::new("Yes, undo all").color(RED)).clicked() {
                            let errs = chrome::undo_all(&mut self.backup);
                            self.confirm_undo = false;
                            self.changed = true;
                            self.refresh();
                            if errs.is_empty() {
                                self.say("Undone: Chrome is back to how it was before Floppa Chrome.", true);
                            } else {
                                self.say(format!("Some settings could not be put back: {}", errs.join("; ")), false);
                            }
                        }
                        if ui.button("Cancel").clicked() {
                            self.confirm_undo = false;
                        }
                    } else if ui.button("Undo all").clicked() {
                        self.confirm_undo = true;
                    }
                }
                if self.chrome_found && ui.button("Open chrome://policy").on_hover_text("Shows every setting Chrome has received. Click \"Reload policies\" there to apply changes right away.").clicked() {
                    if let Some(exe) = chrome::chrome_exe() {
                        let _ = std::process::Command::new(exe).arg("chrome://policy").spawn();
                    }
                }
            });
            if self.changed {
                ui.label(RichText::new("Most changes work right away. If one doesn't show yet, open chrome://policy and click \"Reload policies\", or restart Chrome.").color(GREY).small());
            }
            if chrome::policy_count() > 0 {
                ui.label(RichText::new("While settings are set, Chrome's menu says \"Managed by your organization\". That is normal and only means these settings are locked in. It disappears after Undo all.").color(GREY).small());
            }
        });
        if self.whats_new {
            egui::Frame::group(ui.style()).stroke(egui::Stroke::new(1.0, ACCENT)).show(ui, |ui| {
                ui.set_width(ui.available_width());
                ui.horizontal(|ui| {
                    ui.label(RichText::new(format!("Updated to v{}", crate::VERSION)).strong().color(ACCENT));
                    if ui.small_button("OK").clicked() {
                        self.whats_new = false;
                    }
                });
                ui.label(crate::WHATS_NEW);
            });
        }
        if let Some((m, ok, t)) = &self.status {
            if t.elapsed() < Duration::from_secs(12) {
                ui.label(RichText::new(m).color(if *ok { ACCENT } else { RED }));
                ctx.request_repaint_after(Duration::from_millis(500));
            }
        }
    }

    fn update_bar(&mut self, ui: &mut egui::Ui, ctx: &egui::Context) {
        let st = self.upd.lock().unwrap().clone();
        ui.horizontal_wrapped(|ui| {
            let (t, c) = match &st {
                update::State::Checking => ("Checking for updates...".to_string(), GREY),
                update::State::UpToDate => ("Up to date".to_string(), GREY),
                update::State::Downloading(v) => (format!("Downloading v{v}..."), BLUE),
                update::State::Ready(v) => (format!("v{v} installed, restarting..."), ACCENT),
                update::State::Failed(e) => (format!("Update check failed: {e}"), AMBER),
                update::State::Manual => ("Automatic update checks are off".to_string(), GREY),
            };
            ui.label(RichText::new(t).color(c).small());
            if matches!(st, update::State::UpToDate | update::State::Failed(_) | update::State::Manual) && ui.small_button("Check for updates").clicked() {
                self.check_update(ctx);
            }
            let mut au = self.settings.auto_update;
            if ui.checkbox(&mut au, RichText::new("Update automatically (on start and every 30 minutes)").small()).changed() {
                self.settings.auto_update = au;
                self.settings.save();
                if au {
                    self.check_update(ctx);
                } else if matches!(st, update::State::UpToDate | update::State::Failed(_)) {
                    *self.upd.lock().unwrap() = update::State::Manual;
                }
            }
        });
        // while the app stays open: check again every 30 minutes
        if self.settings.auto_update && matches!(st, update::State::UpToDate | update::State::Failed(_)) {
            if self.last_check.elapsed() >= UPDATE_EVERY {
                self.check_update(ctx);
            } else {
                ctx.request_repaint_after(UPDATE_EVERY - self.last_check.elapsed());
            }
        }
        if let update::State::Ready(_) = st {
            let t = *self.upd_ready_at.get_or_insert_with(Instant::now);
            if t.elapsed() > Duration::from_millis(1500) {
                update::restart();
            }
            ctx.request_repaint_after(Duration::from_millis(300));
        }
    }

    fn row(&mut self, ui: &mut egui::Ui, i: usize) {
        let b = &self.list[i];
        let st = self.state[i];
        egui::Frame::group(ui.style()).show(ui, |ui| {
            ui.set_width(ui.available_width());
            ui.horizontal(|ui| {
                let mut on = st == Status::On;
                if toggle(ui, &mut on).changed() {
                    let name = b.name;
                    if self.set(i, on) {
                        self.say(format!("{name}: {}", if on { "on" } else { "off" }), true);
                    } else {
                        self.say(format!("{name}: could not be changed"), false);
                    }
                    self.refresh();
                }
                ui.label(RichText::new(b.name).strong());
                if b.recommended {
                    badge(ui, "Recommended", ACCENT);
                }
                if boosts::not_recommended(b.id) {
                    badge(ui, "Not recommended", AMBER);
                }
                if st == Status::On && self.first.on_before.iter().any(|x| x == b.id) && !self.backup.changed_by_us(b) {
                    badge(ui, "Set before Floppa Chrome", BLUE);
                }
                if st == Status::Mixed {
                    badge(ui, "Set differently by another program", AMBER);
                }
                if chrome::shared_with_floppa_boost(b, &self.fb) {
                    badge(ui, "Also switched in Floppa Boost", BLUE);
                }
                if b.id == "adblock" && self.ubol {
                    badge(ui, "Installed in Chrome", ACCENT);
                }
            });
            ui.label(b.desc);
            if let Some(w) = b.warning {
                ui.label(RichText::new(w).color(AMBER).small());
            }
            if b.id == "adblock" && st == Status::On && !self.ubol {
                ui.label(RichText::new("Chrome installs it on its next start and then asks once whether to enable it. Click \"Enable extension\" there.").color(BLUE).small());
            }
            if let Some(e) = self.errors.get(b.id) {
                ui.label(RichText::new(e).color(RED).small());
            }
        });
    }
}

/// small outlined label
fn badge(ui: &mut egui::Ui, text: &str, col: Color32) {
    egui::Frame::NONE
        .stroke(egui::Stroke::new(1.0, col))
        .corner_radius(4.0)
        .inner_margin(egui::Margin::symmetric(5, 1))
        .show(ui, |ui| {
            ui.label(RichText::new(text).small().color(col));
        });
}

/// switch drawn with shapes only (no font glyphs)
fn toggle(ui: &mut egui::Ui, on: &mut bool) -> egui::Response {
    let size = egui::vec2(40.0, 22.0);
    let (rect, mut resp) = ui.allocate_exact_size(size, egui::Sense::click());
    if resp.clicked() {
        *on = !*on;
        resp.mark_changed();
    }
    let t = ui.ctx().animate_bool_responsive(resp.id, *on);
    let bg = if *on { Color32::from_rgb(0, 160, 70) } else { Color32::from_gray(70) };
    let p = ui.painter();
    p.rect_filled(rect, rect.height() / 2.0, bg);
    let r = rect.height() / 2.0 - 3.0;
    let x = egui::lerp((rect.left() + r + 3.0)..=(rect.right() - r - 3.0), t);
    p.circle_filled(egui::pos2(x, rect.center().y), r, Color32::WHITE);
    resp
}

impl eframe::App for App {
    fn ui(&mut self, root: &mut egui::Ui, _frame: &mut eframe::Frame) {
        let ctx = root.ctx().clone();
        egui::Frame::central_panel(root.style()).show(root, |ui| {
            egui::ScrollArea::vertical().auto_shrink([false, false]).show(ui, |ui| {
                self.header(ui, &ctx);
                self.update_bar(ui, &ctx);
                for cat in [Cat::Privacy, Cat::Speed, Cat::Gaming, Cat::Clean] {
                    ui.add_space(10.0);
                    ui.label(RichText::new(cat.name()).size(17.0).strong().color(ACCENT));
                if cat == Cat::Gaming {
                    ui.label(RichText::new("For when Chrome stays open in the background while you play THE FINALS or other games.").color(GREY).small());
                }
                    for i in 0..self.list.len() {
                        if self.list[i].cat == cat {
                            self.row(ui, i);
                        }
                    }
                }
                ui.add_space(12.0);
                ui.label(RichText::new("Floppa Chrome never touches Google sync, sign-in, Widevine (Netflix), Safe Browsing or extension rules. Backups are kept in C:\\ProgramData\\FloppaChrome.").color(GREY).small());
            });
        });
    }
}
