//! The list of boosts and the pure logic around them (no Windows calls here, so it is tested on Linux).
//! Every policy name and value was checked against Chromium's own policy definitions,
//! see research/chrome-policies.md.

/// Where Chrome reads its policies (64-bit registry view).
pub const POLICY_KEY: &str = r"SOFTWARE\Policies\Google\Chrome";
/// uBlock Origin Lite on the Chrome Web Store
pub const UBOL_ID: &str = "ddkjiahejlhfcafbddmgiahcphecmpfh";
pub const UBOL_KEY: &str = r"SOFTWARE\WOW6432Node\Google\Chrome\Extensions\ddkjiahejlhfcafbddmgiahcphecmpfh";
pub const UBOL_UPDATE_URL: &str = "https://clients2.google.com/service/update2/crx";
/// Windows starts every chrome.exe process with these priorities (Image File Execution Options).
pub const IFEO_CHROME: &str = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\chrome.exe\PerfOptions";

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Cat {
    Privacy,
    Speed,
    Gaming,
    Clean,
}

impl Cat {
    pub fn name(self) -> &'static str {
        match self {
            Cat::Privacy => "Privacy",
            Cat::Speed => "Speed",
            Cat::Gaming => "While gaming",
            Cat::Clean => "Less clutter",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PVal {
    Dword(u32),
    Str(&'static str),
}

/// One value a boost writes.
#[derive(Clone, Copy, Debug)]
pub struct Write {
    pub key: &'static str,
    pub name: &'static str,
    pub val: PVal,
}

const fn pol(name: &'static str, val: PVal) -> Write {
    Write { key: POLICY_KEY, name, val }
}

pub struct Boost {
    pub id: &'static str,
    pub name: &'static str,
    pub desc: &'static str,
    pub cat: Cat,
    pub recommended: bool,
    /// shown in amber when set: what you give up
    pub warning: Option<&'static str>,
    pub writes: &'static [Write],
}

use PVal::*;

/// Boosts that are possible but not recommended: shown with a "Not recommended" label and never switched on by
/// "Apply recommended" or "Turn on all", only one by one (owner's decision 2026-12-14: by default Floppa Chrome
/// must not limit Chrome's RAM or lower its priority).
pub const NOT_RECOMMENDED: &[&str] = &["chrome_yields", "memory_cap"];

pub fn not_recommended(id: &str) -> bool {
    NOT_RECOMMENDED.contains(&id)
}

pub fn all() -> &'static [Boost] {
    ALL
}

pub static ALL: &[Boost] = &[
        // ---------------- Privacy ----------------
        Boost {
            id: "metrics",
            name: "Usage and crash reports off",
            desc: "Chrome stops sending usage statistics and crash reports to Google.",
            cat: Cat::Privacy,
            recommended: true,
            warning: None,
            writes: &[pol("MetricsReportingEnabled", Dword(0))],
        },
        Boost {
            id: "url_data",
            name: "Visited-page data off",
            desc: "Turns off \"Make searches and browsing better\", which sends the addresses of the pages you open to Google.",
            cat: Cat::Privacy,
            recommended: true,
            warning: None,
            writes: &[pol("UrlKeyedAnonymizedDataCollectionEnabled", Dword(0))],
        },
        Boost {
            id: "domain_reliability",
            name: "Connection reports off",
            desc: "Chrome stops reporting connection errors and timings of Google sites back to Google.",
            cat: Cat::Privacy,
            recommended: true,
            warning: None,
            writes: &[pol("DomainReliabilityAllowed", Dword(0))],
        },
        Boost {
            id: "webrtc_logs",
            name: "Call log uploads off",
            desc: "Google services (Meet and others) can no longer collect logs of your browser calls.",
            cat: Cat::Privacy,
            recommended: true,
            warning: None,
            writes: &[pol("WebRtcEventLogCollectionAllowed", Dword(0)), pol("WebRtcTextLogCollectionAllowed", Dword(0))],
        },
        Boost {
            id: "surveys",
            name: "Surveys and feedback off",
            desc: "No more Chrome surveys pop-ups, Safe Browsing surveys, or the feedback tool.",
            cat: Cat::Privacy,
            recommended: true,
            warning: None,
            writes: &[pol("FeedbackSurveysEnabled", Dword(0)), pol("SafeBrowsingSurveysEnabled", Dword(0)), pol("UserFeedbackAllowed", Dword(0))],
        },
        Boost {
            id: "spellcheck_cloud",
            name: "Cloud spell check off",
            desc: "What you type is no longer sent to Google for spell checking. The normal spell check on your PC stays on.",
            cat: Cat::Privacy,
            recommended: true,
            warning: None,
            writes: &[pol("SpellCheckServiceEnabled", Dword(0))],
        },
        Boost {
            id: "error_pages",
            name: "Google error-page suggestions off",
            desc: "When a page doesn't load, Chrome no longer asks Google for similar pages.",
            cat: Cat::Privacy,
            recommended: true,
            warning: None,
            writes: &[pol("AlternateErrorPagesEnabled", Dword(0))],
        },
        Boost {
            id: "ai_training",
            name: "No AI training on your data",
            desc: "Chrome's AI features keep working, but Google may no longer use your prompts and pages to train its AI.",
            cat: Cat::Privacy,
            recommended: true,
            warning: None,
            writes: &[pol("GenAiDefaultSettings", Dword(1))],
        },
        Boost {
            id: "variations",
            name: "Feature tests: security fixes only",
            desc: "Google can no longer try out test features on your Chrome. Critical security and stability fixes still arrive.",
            cat: Cat::Privacy,
            recommended: true,
            warning: None,
            writes: &[pol("ChromeVariations", Dword(1))],
        },
        Boost {
            id: "third_party_cookies",
            name: "Block third-party cookies",
            desc: "Stops ad and tracking companies from following you across sites with cookies.",
            cat: Cat::Privacy,
            recommended: false,
            warning: Some("Some logins inside other sites (embedded sign-in, some comment boxes) can stop working."),
            writes: &[pol("BlockThirdPartyCookies", Dword(1))],
        },
        Boost {
            id: "webrtc_ip",
            name: "Hide your local IP in browser calls",
            desc: "Websites can no longer read your home network address through WebRTC.",
            cat: Cat::Privacy,
            recommended: false,
            warning: Some("Video and voice calls in the browser can take a bit longer to connect."),
            writes: &[pol("WebRtcIPHandling", Str("default_public_interface_only"))],
        },
        Boost {
            id: "search_suggest",
            name: "No search suggestions while typing",
            desc: "What you type in the address bar is only sent when you press Enter.",
            cat: Cat::Privacy,
            recommended: false,
            warning: Some("No suggestions appear while you type."),
            writes: &[pol("SearchSuggestEnabled", Dword(0))],
        },
        Boost {
            id: "preload",
            name: "No page preloading",
            desc: "Chrome stops loading pages in advance that it guesses you might open.",
            cat: Cat::Privacy,
            recommended: false,
            warning: Some("Pages open slightly slower."),
            writes: &[pol("NetworkPredictionOptions", Dword(2))],
        },
        Boost {
            id: "payment_query",
            name: "No payment-method checks by sites",
            desc: "Websites can no longer ask Chrome which payment methods you have saved.",
            cat: Cat::Privacy,
            recommended: false,
            warning: Some("Some quick-pay buttons (like Google Pay) may not show up in shops."),
            writes: &[pol("PaymentMethodQueryEnabled", Dword(0))],
        },
        // ---------------- Speed ----------------
        Boost {
            id: "adblock",
            name: "uBlock Origin Lite adblocker",
            desc: "Adds the uBlock Origin Lite adblocker from the Chrome Web Store. Blocks ads and trackers, so pages load faster. Chrome asks once whether to enable it.",
            cat: Cat::Speed,
            recommended: true,
            warning: None,
            writes: &[Write { key: UBOL_KEY, name: "update_url", val: Str(UBOL_UPDATE_URL) }],
        },
        Boost {
            id: "background_mode",
            name: "Chrome fully closes",
            desc: "Chrome stops running in the background after you close it, so games get that RAM and CPU.",
            cat: Cat::Gaming,
            recommended: true,
            warning: None,
            writes: &[pol("BackgroundModeEnabled", Dword(0))],
        },
        Boost {
            id: "hw_accel",
            name: "Graphics acceleration always on",
            desc: "Chrome always uses your graphics card for drawing pages and video.",
            cat: Cat::Speed,
            recommended: true,
            warning: None,
            writes: &[pol("HardwareAccelerationModeEnabled", Dword(1))],
        },
        Boost {
            id: "memory_saver",
            name: "Memory Saver on, maximum savings",
            desc: "Tabs you haven't used for a while go to sleep sooner and free their memory and CPU, so the game has more room.",
            cat: Cat::Gaming,
            recommended: false,
            warning: Some("Sleeping tabs reload when you open them again. Tabs playing audio or video never sleep."),
            writes: &[pol("HighEfficiencyModeEnabled", Dword(1)), pol("MemorySaverModeSavings", Dword(2))],
        },
        Boost {
            id: "local_ai_model",
            name: "Remove the local AI model",
            desc: "Deletes Chrome's downloaded on-device AI model (several GB) and stops it from downloading and running on your graphics card in the background.",
            cat: Cat::Gaming,
            recommended: false,
            warning: Some("Chrome features that run AI on your PC stop working."),
            writes: &[pol("GenAILocalFoundationalModelSettings", Dword(1))],
        },
        // ---------------- While gaming ----------------
        Boost {
            id: "tab_freezing",
            name: "Background tabs freeze",
            desc: "Tabs you aren't looking at get paused after a while: their scripts and timers stop, so they use no CPU while you play. They stay loaded and continue instantly when you click them. Tabs playing audio or video, or in a call, keep running. Needs Chrome 155 or newer.",
            cat: Cat::Gaming,
            recommended: true,
            warning: None,
            writes: &[pol("BackgroundTabFreezingEnabled", Dword(1))],
        },
        Boost {
            id: "timer_throttle",
            name: "Background tab timers slowed down",
            desc: "Locks on Chrome's strongest timer saving: tabs that have been in the background for 5 minutes wake up at most once a minute instead of constantly. Chrome normally decides this itself, and some settings or sites can switch it off. Applies to tabs opened after Chrome restarts.",
            cat: Cat::Gaming,
            recommended: true,
            warning: None,
            writes: &[pol("IntensiveWakeUpThrottlingEnabled", Dword(1))],
        },
        Boost {
            id: "chrome_yields",
            name: "Chrome gives way to your game",
            desc: "Windows starts Chrome with below-normal CPU priority and low disk priority, so when THE FINALS and Chrome want the CPU at the same time, the game goes first. Chrome's sound keeps its own higher priority, so a stream or music in the background doesn't crackle. When nothing else is running, Chrome is just as fast. Applies after Chrome restarts.",
            cat: Cat::Gaming,
            recommended: false,
            warning: Some("While the game uses every CPU core, a video playing in Chrome can drop some frames."),
            writes: &[
                Write { key: IFEO_CHROME, name: "CpuPriorityClass", val: Dword(5) },
                Write { key: IFEO_CHROME, name: "IoPriority", val: Dword(1) },
                pol("AudioProcessHighPriorityEnabled", Dword(1)),
            ],
        },
        Boost {
            id: "memory_cap",
            name: "Chrome RAM limit: 4 GB",
            desc: "Once Chrome uses more than 4 GB of RAM, it puts the tabs you haven't used to sleep, so Chrome can't eat the memory THE FINALS needs.",
            cat: Cat::Gaming,
            recommended: false,
            warning: Some("With many heavy tabs open, more of them reload when you switch back to them."),
            writes: &[pol("TotalMemoryLimitMb", Dword(4096))],
        },
        Boost {
            id: "dns_checks",
            name: "No network checks on start",
            desc: "Chrome stops sending made-up DNS lookups and test requests on every start and every network change (they check whether your internet provider redirects unknown addresses).",
            cat: Cat::Gaming,
            recommended: true,
            warning: None,
            writes: &[pol("DNSInterceptionChecksEnabled", Dword(0))],
        },
        Boost {
            id: "network_time",
            name: "No time checks with Google",
            desc: "Chrome stops asking a Google server for the exact time now and then. Windows already keeps your clock right.",
            cat: Cat::Gaming,
            recommended: true,
            warning: None,
            writes: &[pol("BrowserNetworkTimeQueriesEnabled", Dword(0))],
        },
        Boost {
            id: "cast_off",
            name: "Google Cast off",
            desc: "Chrome stops searching your home network for TVs and speakers to cast to.",
            cat: Cat::Gaming,
            recommended: false,
            warning: Some("You can't cast tabs or videos from Chrome to a TV or Chromecast anymore."),
            writes: &[pol("EnableMediaRouter", Dword(0))],
        },
        Boost {
            id: "autoplay_off",
            name: "No video autoplay",
            desc: "Videos and sounds on websites don't start by themselves, so a forgotten tab can't suddenly start playing while you're in a match.",
            cat: Cat::Gaming,
            recommended: false,
            warning: Some("You click play yourself on YouTube, Twitch and other sites. Applies to tabs opened after the change."),
            writes: &[pol("AutoplayAllowed", Dword(0))],
        },
        // ---------------- Less clutter ----------------
        Boost {
            id: "promotions",
            name: "Promotions and shopping off",
            desc: "No promotion tabs, media recommendations or price-tracking pop-ups.",
            cat: Cat::Clean,
            recommended: true,
            warning: None,
            writes: &[pol("PromotionsEnabled", Dword(0)), pol("MediaRecommendationsEnabled", Dword(0)), pol("ShoppingListEnabled", Dword(0))],
        },
        Boost {
            id: "ntp_cards",
            name: "New Tab cards off",
            desc: "The New Tab page no longer shows suggestion cards (recipes, shopping carts and so on).",
            cat: Cat::Clean,
            recommended: true,
            warning: None,
            writes: &[pol("NTPCardsVisible", Dword(0))],
        },
        Boost {
            id: "gemini",
            name: "Gemini in Chrome off",
            desc: "Removes the Gemini button and side panel from Chrome. Other AI extensions are not affected.",
            cat: Cat::Clean,
            recommended: false,
            warning: Some("Gemini can't be used inside Chrome anymore (gemini.google.com still works)."),
            writes: &[pol("GeminiSettings", Dword(1))],
        },
        Boost {
            id: "ai_mode",
            name: "AI Mode in the address bar off",
            desc: "Removes Google's AI Mode button from the address bar and the New Tab search box.",
            cat: Cat::Clean,
            recommended: false,
            warning: None,
            writes: &[pol("AIModeSettings", Dword(1))],
        },
        Boost {
            id: "labs_icon",
            name: "Experiments icon off",
            desc: "Hides the Chrome Labs flask icon from the toolbar.",
            cat: Cat::Clean,
            recommended: false,
            warning: None,
            writes: &[pol("BrowserLabsEnabled", Dword(0))],
        },
];

/// What a single registry value looks like right now (mirrors reg::Val without the Windows types).
#[derive(Clone, Debug, PartialEq)]
pub enum Cur {
    Dword(u32),
    Str(String),
    Other,
    Missing,
}

pub fn matches(cur: &Cur, want: &PVal) -> bool {
    match (cur, want) {
        (Cur::Dword(a), PVal::Dword(b)) => a == b,
        (Cur::Str(a), PVal::Str(b)) => a.eq_ignore_ascii_case(b),
        _ => false,
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Status {
    /// every value is set the way the boost wants
    On,
    /// nothing is set by anyone
    Off,
    /// some values set, others not, or set to a different value (by another tool or admin)
    Mixed,
}

pub fn status(cur: &[Cur], b: &Boost) -> Status {
    let ok = b.writes.iter().zip(cur).filter(|(w, c)| matches(c, &w.val)).count();
    if ok == b.writes.len() {
        Status::On
    } else if ok == 0 && cur.iter().all(|c| *c == Cur::Missing) {
        Status::Off
    } else {
        Status::Mixed
    }
}

/// Checks that no two boosts write the same value (a release must fail on this).
#[allow(dead_code)]
pub fn conflicts(list: &[Boost]) -> Vec<String> {
    let mut seen: Vec<(&str, &str, &str)> = Vec::new();
    let mut out = Vec::new();
    for b in list {
        for w in b.writes {
            if let Some((_, _, other)) = seen.iter().find(|(k, n, _)| k.eq_ignore_ascii_case(w.key) && n.eq_ignore_ascii_case(w.name)) {
                out.push(format!("{} and {} both change {}", other, b.id, w.name));
            }
            seen.push((w.key, w.name, b.id));
        }
    }
    let mut ids: Vec<&str> = list.iter().map(|b| b.id).collect();
    ids.sort();
    for p in ids.windows(2) {
        if p[0] == p[1] {
            out.push(format!("duplicate id {}", p[0]));
        }
    }
    out
}

/// Settings that must never be changed by Floppa Chrome (sync, Netflix DRM, extensions like Claude in Chrome).
pub const NEVER_TOUCH: &[&str] = &[
    "SyncDisabled",
    "BrowserSignin",
    "ComponentUpdatesEnabled",
    "ExtensionInstallBlocklist",
    "ExtensionInstallForcelist",
    "ExtensionSettings",
    "ExtensionInstallAllowlist",
    "SafeBrowsingProtectionLevel",
    "PasswordLeakDetectionEnabled",
];

#[allow(dead_code)]
pub fn forbidden(list: &[Boost]) -> Vec<String> {
    let mut out = Vec::new();
    for b in list {
        for w in b.writes {
            if NEVER_TOUCH.iter().any(|n| n.eq_ignore_ascii_case(w.name)) {
                out.push(format!("{} changes {}, which must stay untouched", b.id, w.name));
            }
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn list_is_clean() {
        let l = all();
        assert!(conflicts(l).is_empty(), "{:?}", conflicts(l));
        assert!(forbidden(l).is_empty(), "{:?}", forbidden(l));
        for b in l {
            assert!(!b.writes.is_empty());
            assert!(!b.recommended || b.warning.is_none(), "{} is recommended but has a warning", b.id);
        }
    }

    #[test]
    fn not_recommended_are_optional_with_warning() {
        for id in NOT_RECOMMENDED {
            let b = all().iter().find(|b| b.id == *id).expect("unknown id in NOT_RECOMMENDED");
            assert!(!b.recommended && b.warning.is_some(), "{id}");
        }
    }

    #[test]
    fn status_logic() {
        let l = all();
        let s = l.iter().find(|b| b.id == "surveys").unwrap();
        assert_eq!(status(&[Cur::Missing, Cur::Missing, Cur::Missing], s), Status::Off);
        assert_eq!(status(&[Cur::Dword(0), Cur::Dword(0), Cur::Dword(0)], s), Status::On);
        assert_eq!(status(&[Cur::Dword(0), Cur::Missing, Cur::Dword(0)], s), Status::Mixed);
        assert_eq!(status(&[Cur::Dword(1), Cur::Missing, Cur::Missing], s), Status::Mixed);
        let ip = l.iter().find(|b| b.id == "webrtc_ip").unwrap();
        assert_eq!(status(&[Cur::Str("Default_Public_Interface_Only".into())], ip), Status::On);
    }

    #[test]
    fn conflict_detection_works() {
        static W: [Write; 1] = [Write { key: POLICY_KEY, name: "X", val: PVal::Dword(1) }];
        let mk = |id| Boost { id, name: "", desc: "", cat: Cat::Clean, recommended: false, warning: None, writes: &W };
        assert_eq!(conflicts(&[mk("a"), mk("b")]).len(), 1);
    }
}
