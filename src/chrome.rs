//! Reads and changes Chrome's policies in the registry, with a backup of every value we change,
//! so "Undo all" puts back exactly what was there before.

use crate::boosts::{self, Boost, Cur, PVal, Status};
use crate::reg::{self, Root, Val};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::path::PathBuf;

pub fn data_dir() -> PathBuf {
    let base = std::env::var("ProgramData").unwrap_or_else(|_| r"C:\ProgramData".into());
    let d = PathBuf::from(base).join("FloppaChrome");
    let _ = std::fs::create_dir_all(&d);
    d
}

fn to_cur(v: Val) -> Cur {
    match v {
        Val::Dword(d) => Cur::Dword(d),
        Val::Str(s) => Cur::Str(s),
        Val::Missing => Cur::Missing,
        Val::Bin(_) => Cur::Other,
    }
}

fn to_val(p: &PVal) -> Val {
    match p {
        PVal::Dword(d) => Val::Dword(*d),
        PVal::Str(s) => Val::Str((*s).to_string()),
    }
}

fn bkey(key: &str, name: &str) -> String {
    format!("{key}|{name}")
}

/// Original values of everything Floppa Chrome changed ("key|name" -> value before).
#[derive(Default, Serialize, Deserialize, Clone)]
pub struct Backup {
    pub orig: BTreeMap<String, Val>,
}

impl Backup {
    fn path() -> PathBuf {
        data_dir().join("backup.json")
    }
    pub fn load() -> Self {
        std::fs::read_to_string(Self::path()).ok().and_then(|t| serde_json::from_str(&t).ok()).unwrap_or_default()
    }
    fn save(&self) -> Result<(), String> {
        let t = serde_json::to_string_pretty(self).map_err(|e| e.to_string())?;
        std::fs::write(Self::path(), t).map_err(|e| format!("could not save the backup: {e}"))
    }
    pub fn changed_by_us(&self, b: &Boost) -> bool {
        b.writes.iter().any(|w| self.orig.contains_key(&bkey(w.key, w.name)))
    }
}

pub fn current(b: &Boost) -> Vec<Cur> {
    b.writes.iter().map(|w| to_cur(reg::read(Root::HKLM, w.key, w.name))).collect()
}

pub fn status(b: &Boost) -> Status {
    boosts::status(&current(b), b)
}

/// Switches a boost on. The old values are backed up first (only the first time, so the
/// backup always holds the value from before Floppa Chrome).
pub fn apply(b: &Boost, backup: &mut Backup) -> Result<(), String> {
    for w in b.writes {
        let k = bkey(w.key, w.name);
        if !backup.orig.contains_key(&k) {
            backup.orig.insert(k, reg::read(Root::HKLM, w.key, w.name));
        }
    }
    backup.save()?;
    for w in b.writes {
        reg::write(Root::HKLM, w.key, w.name, &to_val(&w.val))?;
    }
    Ok(())
}

/// Switches a boost off: puts back what was there before Floppa Chrome.
/// A value that was already set before Floppa Chrome (no backup) is removed.
pub fn revert(b: &Boost, backup: &mut Backup) -> Result<(), String> {
    for w in b.writes {
        let k = bkey(w.key, w.name);
        let old = backup.orig.get(&k).cloned().unwrap_or(Val::Missing);
        reg::write(Root::HKLM, w.key, w.name, &old)?;
        backup.orig.remove(&k);
    }
    backup.save()?;
    cleanup_empty_keys();
    Ok(())
}

/// Puts back every value Floppa Chrome ever changed.
pub fn undo_all(backup: &mut Backup) -> Vec<String> {
    let mut errors = Vec::new();
    let entries: Vec<(String, Val)> = backup.orig.iter().map(|(k, v)| (k.clone(), v.clone())).collect();
    for (k, v) in entries {
        let Some((key, name)) = k.split_once('|') else { continue };
        match reg::write(Root::HKLM, key, name, &v) {
            Ok(()) => {
                backup.orig.remove(&k);
            }
            Err(e) => errors.push(e),
        }
    }
    if let Err(e) = backup.save() {
        errors.push(e);
    }
    cleanup_empty_keys();
    errors
}

/// Deletes our keys when nothing is left in them, so Chrome stops saying it is "managed"
/// once no policy is set. Keys with anything in them (from other tools) are left alone.
fn cleanup_empty_keys() {
    let ifeo_exe = boosts::IFEO_CHROME.trim_end_matches(r"\PerfOptions");
    for path in [boosts::UBOL_KEY, boosts::POLICY_KEY, boosts::IFEO_CHROME, ifeo_exe] {
        if reg::key_exists(Root::HKLM, path) && reg::values(Root::HKLM, path).is_empty() && reg::subkeys(Root::HKLM, path).is_empty() {
            let w: Vec<u16> = path.encode_utf16().chain(std::iter::once(0)).collect();
            unsafe {
                windows_sys::Win32::System::Registry::RegDeleteKeyExW(
                    windows_sys::Win32::System::Registry::HKEY_LOCAL_MACHINE,
                    w.as_ptr(),
                    windows_sys::Win32::System::Registry::KEY_WOW64_64KEY,
                    0,
                );
            }
        }
    }
}

/// Registry values that Floppa Boost has switched (it has its own Chrome boosts too).
/// Its backup keys look like "boost_id|HKLM|path|name".
pub fn floppa_boost_values() -> Vec<String> {
    let Ok(ad) = std::env::var("APPDATA") else { return vec![] };
    let p = PathBuf::from(ad).join("FloppaBoost").join("backup.json");
    let Some(v) = std::fs::read(&p).ok().and_then(|b| serde_json::from_slice::<serde_json::Value>(&b).ok()) else { return vec![] };
    v.get("reg")
        .and_then(|r| r.as_object())
        .map(|m| {
            m.keys()
                .filter_map(|k| {
                    let parts: Vec<&str> = k.splitn(4, '|').collect();
                    (parts.len() == 4 && parts[1] == "HKLM").then(|| format!("{}|{}", parts[2], parts[3]).to_lowercase())
                })
                .collect()
        })
        .unwrap_or_default()
}

/// true if Floppa Boost also switches one of this boost's values
pub fn shared_with_floppa_boost(b: &Boost, fb: &[String]) -> bool {
    b.writes.iter().any(|w| fb.iter().any(|x| *x == format!("{}|{}", w.key, w.name).to_lowercase()))
}

/// How many Chrome policies are set right now (by anyone).
pub fn policy_count() -> usize {
    reg::values(Root::HKLM, boosts::POLICY_KEY).len() + reg::subkeys(Root::HKLM, boosts::POLICY_KEY).len()
}

/// Chrome's install, if found
pub fn chrome_exe() -> Option<PathBuf> {
    let mut c = Vec::new();
    for v in ["ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"] {
        if let Ok(b) = std::env::var(v) {
            c.push(PathBuf::from(b).join(r"Google\Chrome\Application\chrome.exe"));
        }
    }
    c.into_iter().find(|p| p.exists())
}

/// true if uBlock Origin Lite is installed in any Chrome profile of this user
pub fn ubol_installed() -> bool {
    let Ok(la) = std::env::var("LOCALAPPDATA") else { return false };
    let ud = PathBuf::from(la).join(r"Google\Chrome\User Data");
    let Ok(rd) = std::fs::read_dir(&ud) else { return false };
    rd.flatten().any(|e| e.path().join("Extensions").join(boosts::UBOL_ID).exists())
}

/// Boost ids that were already on the first time Floppa Chrome looked (shown as "set before Floppa Chrome").
#[derive(Default, Serialize, Deserialize)]
pub struct FirstScan {
    pub done: bool,
    pub on_before: Vec<String>,
}

impl FirstScan {
    fn path() -> PathBuf {
        data_dir().join("first_scan.json")
    }
    pub fn load_or_record(list: &[Boost], backup: &Backup) -> Self {
        if let Some(f) = std::fs::read_to_string(Self::path()).ok().and_then(|t| serde_json::from_str::<FirstScan>(&t).ok()) {
            if f.done {
                return f;
            }
        }
        let on_before = list
            .iter()
            .filter(|b| !backup.changed_by_us(b) && status(b) == Status::On)
            .map(|b| b.id.to_string())
            .collect();
        let f = FirstScan { done: true, on_before };
        if let Ok(t) = serde_json::to_string_pretty(&f) {
            let _ = std::fs::write(Self::path(), t);
        }
        f
    }
}

#[derive(Serialize, Deserialize)]
pub struct Settings {
    pub auto_update: bool,
}

impl Default for Settings {
    fn default() -> Self {
        Self { auto_update: true }
    }
}

impl Settings {
    fn path() -> PathBuf {
        data_dir().join("settings.json")
    }
    pub fn load() -> Self {
        std::fs::read_to_string(Self::path()).ok().and_then(|t| serde_json::from_str(&t).ok()).unwrap_or_default()
    }
    pub fn save(&self) {
        if let Ok(t) = serde_json::to_string_pretty(self) {
            let _ = std::fs::write(Self::path(), t);
        }
    }
}
