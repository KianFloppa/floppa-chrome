# Chrome policy research (2026-12-12)

Source of truth: Chromium's own policy definitions,
`components/policy/resources/templates/policy_definitions/` at commit
`c8c6a7c06561bc19d54fdd275564cfd747266f21` (2026-12-12). Every policy Floppa Chrome uses was checked
there for its exact name, value type, allowed values and whether it is deprecated.

Chrome reads these policies from `HKLM\SOFTWARE\Policies\Google\Chrome` (needs admin) and watches that key,
so most changes apply without restarting Chrome. `chrome://policy` lists everything that is set.
While any policy is set, Chrome shows "Your browser is managed by your organization" in its menu. That is
normal and goes away after "Undo all".

## Hard rules (the reasons for Floppa Chrome existing instead of a custom browser)

Never touched by Floppa Chrome, because they would break the things the owner needs:

| Policy | Why it stays untouched |
|---|---|
| `SyncDisabled`, `BrowserSignin` | Google account sync must keep working |
| `ComponentUpdatesEnabled` | Widevine (Netflix, Spotify DRM) is delivered as a component |
| `ExtensionInstallBlocklist`, `ExtensionSettings`, `ExtensionInstallForcelist` | Claude in Chrome and the user's own extensions must keep working |
| `SafeBrowsingProtectionLevel`, `PasswordLeakDetectionEnabled` | real security features, not tracking |

Background: Google blocked Chrome Sync for all third-party Chromium browsers in March 2021, Claude in Chrome
only supports Google Chrome, and Widevine needs a Google license. That is why Floppa Chrome tunes the real Chrome
(see the comparison in README.md).

## Policies used

| Floppa Chrome boost | Policy | Value | Notes from the definition |
|---|---|---|---|
| Usage and crash reports off | `MetricsReportingEnabled` | 0 | chrome 8+ |
| Visited-page data off | `UrlKeyedAnonymizedDataCollectionEnabled` | 0 | the "Make searches and browsing better" setting |
| Domain reliability reports off | `DomainReliabilityAllowed` | 0 | chrome 111+ |
| WebRTC log uploads off | `WebRtcEventLogCollectionAllowed`, `WebRtcTextLogCollectionAllowed` | 0, 0 | logs from Google services (Meet etc.) |
| Surveys off | `FeedbackSurveysEnabled`, `SafeBrowsingSurveysEnabled` | 0, 0 | |
| Feedback tool off | `UserFeedbackAllowed` | 0 | |
| Cloud spell check off | `SpellCheckServiceEnabled` | 0 | local spell check stays |
| Google error-page suggestions off | `AlternateErrorPagesEnabled` | 0 | |
| Google AI training on your data off | `GenAiDefaultSettings` | 1 | 1 = AI features allowed, Google may not train on your content |
| Feature experiments: security fixes only | `ChromeVariations` | 1 | 2 (all off) is marked not recommended by Google, so we use 1 |
| Promotions and shopping off | `PromotionsEnabled`, `MediaRecommendationsEnabled`, `ShoppingListEnabled` | 0, 0, 0 | |
| New Tab cards off | `NTPCardsVisible` | 0 | |
| Background mode off | `BackgroundModeEnabled` | 0 | Chrome fully exits when the last window closes |
| Graphics acceleration locked on | `HardwareAccelerationModeEnabled` | 1 | |
| uBlock Origin Lite | external extension key, not a policy | `update_url` | `HKLM\SOFTWARE\WOW6432Node\Google\Chrome\Extensions\ddkjiahejlhfcafbddmgiahcphecmpfh`; Chrome asks once to enable it, the user can remove it normally |

Optional (off by default, each has a warning in the app):

| Boost | Policy | Value | Trade-off |
|---|---|---|---|
| Block third-party cookies | `BlockThirdPartyCookies` | 1 | some embedded logins break |
| Hide local IP in WebRTC | `WebRtcIPHandling` | `default_public_interface_only` | browser calls may connect slower |
| No search suggestions while typing | `SearchSuggestEnabled` | 0 | keystrokes no longer go to Google, no suggestions |
| No page preloading | `NetworkPredictionOptions` | 2 | pages open a bit slower |
| No payment-method checks by sites | `PaymentMethodQueryEnabled` | 0 | some quick-pay buttons disappear |
| Gemini in Chrome off | `GeminiSettings` | 1 | chrome.win 137+ |
| AI Mode in address bar off | `AIModeSettings` | 1 | chrome 138+ |
| Local AI model removed | `GenAILocalFoundationalModelSettings` | 1 | deletes the downloaded on-device model (several GB); on-device AI features stop |
| Memory Saver on | `HighEfficiencyModeEnabled` | 1 | inactive tabs sleep and reload when opened |
| Browser labs icon off | `BrowserLabsEnabled` | 0 | cosmetic |

## While gaming (added 2026-12-12, v0.2.0)

Goal: Chrome open in the background uses as little CPU, RAM, disk and network as possible while THE FINALS runs.
Checked against the same Chromium source (descriptions quoted from the policy definitions).

| Boost | Setting | Value | Notes |
|---|---|---|---|
| Background tabs freeze (recommended) | `BackgroundTabFreezingEnabled` | 1 | chrome 155+. Pauses JS and timers of inactive background tabs; tabs with audio, video, capture or WebRTC are not frozen |
| Background tab timers slowed (recommended) | `IntensiveWakeUpThrottlingEnabled` | 1 | chrome 85+. Background tabs older than 5 min wake at most once a minute. Unset = Chrome's own logic, users and sites can turn it off. Applies per renderer process, so after a Chrome restart |
| No network checks on start (recommended) | `DNSInterceptionChecksEnabled` | 0 | the checks cause DNS and HTTP traffic on start-up and every DNS config change |
| No time checks with Google (recommended) | `BrowserNetworkTimeQueriesEnabled` | 0 | occasional queries to a Google time server |
| Chrome gives way to your game (optional) | IFEO `chrome.exe\PerfOptions` `CpuPriorityClass` 5, `IoPriority` 1, plus policy `AudioProcessHighPriorityEnabled` 1 | | Windows starts chrome.exe below normal CPU and low I/O priority (same mechanism Floppa Boost uses for updaters). The audio policy (chrome.win 90+) puts Chrome's audio process above normal so background audio doesn't crackle. Google says that policy will be removed in the future: the boost still works without it, only the audio part goes away. Trade-off: video in Chrome can drop frames while the game saturates every core |
| Chrome RAM limit 4 GB (optional) | `TotalMemoryLimitMb` | 4096 | chrome.win 79+. Tabs get discarded once Chrome uses more; not a hard cap |
| Memory Saver, maximum (optional) | `HighEfficiencyModeEnabled` 1 + `MemorySaverModeSavings` 2 | | 2 = tabs become inactive after a shorter time |
| Google Cast off (optional) | `EnableMediaRouter` | 0 | stops Cast device discovery on the home network |
| No video autoplay (optional) | `AutoplayAllowed` | 0 | applies to newly opened tabs |

Checked and not used for this round:

| Setting | Reason |
|---|---|
| `ForceForegroundPriorityForAllTabs` | default is already off (background tabs deprioritized); setting it adds nothing |
| `BatterySaverModeAvailability` | only acts on battery power, desktops have none |
| `ProcessIsolationEnabled`, `RendererAppContainerEnabled`, `RestrictCoreSharingOnRenderer`, `SitePerProcess` | security features, never weakened |
| `WebAudioOutputBufferingEnabled` | trades audio latency for fewer glitches; no effect on the game |

## Overlap with Floppa Boost

Floppa Boost has two Chrome boosts of its own: "Chrome doesn't keep running after you close it" (`BackgroundModeEnabled`)
and "Browsers don't download a local AI model" (`GenAILocalFoundationalModelSettings`). Both apps read the live registry,
so they always show the true state. Floppa Chrome reads Floppa Boost's backup (`%APPDATA%\FloppaBoost\backup.json`)
and marks those switches "Also switched in Floppa Boost".

## Checked and not used

| Policy | Reason |
|---|---|
| `PrivacySandboxAdTopicsEnabled`, `PrivacySandboxSiteEnabledAdsEnabled`, `PrivacySandboxAdMeasurementEnabled`, `PrivacySandboxPromptEnabled` | deprecated |
| `SafeBrowsingExtendedReportingEnabled` | deprecated, supported only up to 144 |
| `RelatedWebsiteSetsEnabled` | deprecated, supported up to 152 |
| `PrivacySandboxFingerprintingProtectionEnabled` | deprecated, supported 140-145 |
| `HistorySearchSettings`, `TabOrganizerSettings`, `AutofillPredictionSettings`, `LensOverlaySettings` | deprecated |
| `PromotionalTabsEnabled` | deprecated, `PromotionsEnabled` replaces it |
| `NTPContentSuggestionsEnabled` | Android and iOS only |
| `ExtensionManifestV2Availability` | deprecated (supported up to 138) |
| `ChromeVariations` = 2 | Google says it can delay critical security fixes |
| `ComponentUpdatesEnabled` = 0 | would break Widevine (Netflix) |
| `DnsOverHttpsMode` | Chrome's default on home PCs is already "automatic" |
