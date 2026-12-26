# Foghorn: quiet hours evaluated in the wrong timezone

Quiet hours suppress push and hold non-urgent mail between two local times. "Local" is the principal's profile timezone, not the handset's. The profile timezone is set at signup from the browser and changes only when the person edits it. It does not follow them when they travel or relocate.

Effect: someone who moved from Lisbon to Tokyo and never touched the setting has quiet hours that begin mid-morning and end before bedtime. Alerts arrive through the night and are withheld during the working day.

`nimctl foghorn prefs show <principal-id>` prints the stored timezone and the window.

The fix is in the person's own settings: Notifications > Quiet hours > Timezone. An "Automatic" option exists since 6.6, which follows the timezone reported by the most recently active replica. It is off by default for accounts created earlier.

Security alerts ignore quiet hours and always will.
