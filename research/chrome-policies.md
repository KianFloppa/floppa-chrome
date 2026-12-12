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
