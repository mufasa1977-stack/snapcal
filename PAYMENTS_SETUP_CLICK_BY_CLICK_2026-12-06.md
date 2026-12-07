# SnapCal: turn on payments, click by click (2026-12-06)

Written by Claude for Tariq. Plan step 4 of `apps/PLAN_SNAPCAL_2026-12-05.md`.
Nothing here has been done yet. Nothing here costs money except the Google Play
developer fee if that account does not exist yet ($25, one time, Google's price).

## Read this first: the app package we have cannot take a payment

The only Play-ready file on disk (`native_build/android_package/SnapCal - AI Calorie Coach.aab`,
built 2026-07-14) is a web wrapper: it opens the live web page inside a shell.
The payment code only works in the other build, the native one in `android/`.
In the wrapper, the Buy button never reaches Google, so nobody could pay.

What that means:

- Do NOT upload the July 14 file to Play. Claude builds a new one from `android/` first.
- The native build is stale: its copy of the app is from July 14 (6,544 lines; the live page is 8,259).
  Claude re-syncs it before building. That is Claude's work, not yours.
- Both builds use the same app id, `com.xionprotech.snapcal`, and the same signing key
  (`native_build/android_package/signing.keystore`). Keep that file. Losing it means a new app listing.
- Checked 12-06: this computer has NO Android build tools (no Java, no Android SDK found).
  Both are free downloads (a Java kit and Google's Android tools, a few GB). Installing them
  is the first thing Part B needs. Say "install android tools" and Claude does it.

## What is already in place (checked in the code today)

| Piece | State |
|---|---|
| Paywall screen | Shows Annual $39.99 and Monthly $7.99. Annual is the default. |
| Buy button | Asks for package `$rc_annual` or `$rc_monthly` |
| Access name the app checks | `premium` |
| App keys in `billing.src.js` | Placeholders (`appl_REPLACE_ME`, `goog_REPLACE_ME`) |
| Server check (`app.py`) | Live since 12-05. Asks RevenueCat who paid. With no secret key set, nobody counts as paid. |
| Testers | Never see the paywall while `SNAPCAL_CLOSED_TESTING` is on (it is on) |

The names in the right column must be typed exactly as shown in the steps below.

## Order of work

Android first. Apple needs a $99 a year developer account and a Mac build, so it waits
until Android has a first payer.

Each part says who does it. Your parts are accounts, payments and secret keys.

### Part A. Google Play: create the app record (Tariq, about 20 min)

1. Open https://play.google.com/console and sign in with the business Google account.
2. If it asks you to create a developer account: choose Organization, XIONPROTECH LLC, pay the $25. (Yours.)
3. Click **Create app**. Name: `SnapCal - AI Calorie Coach`. Language: English (US). App. Free. Tick the two declarations. **Create app**.
4. Left menu, **Monetize with Play** > **Payments profile** (or the banner that says "Set up a merchant account"). Fill in the business and bank details. (Yours. Subscriptions cannot be created without it.)
5. Tell Claude "play record made".

### Part B. First upload (Claude builds, Tariq uploads, about 10 min for you)

Google will not let anyone create a subscription until one build with the billing
code has been uploaded.

1. Claude re-syncs the native app, builds a signed file, and tells you the path.
2. In Play Console: **Test and release** > **Testing** > **Internal testing** > **Create new release**.
3. Upload the file Claude named. Release name: leave as filled. **Next** > **Save and publish**.
4. Same page, **Testers** tab: create an email list with your own Gmail on it. Save.
5. **Settings** (bottom of the left menu, account level) > **License testing**: add the same Gmail. This makes test purchases free.

### Part C. Create the two subscriptions in Play (Tariq, about 10 min)

1. In the app: **Monetize with Play** > **Products** > **Subscriptions** > **Create subscription**.
2. Product ID: `snapcal_premium`. Name: `SnapCal Premium`. **Create**.
3. **Add base plan**. Base plan ID: `monthly`. Type: Auto-renewing. Billing period: Monthly. Price: **7.99 USD**, then "Update prices" for all countries. **Save**, then **Activate**.
4. **Add base plan** again. Base plan ID: `annual`. Auto-renewing. Yearly. Price: **39.99 USD**. **Save**, then **Activate**.

Price note: $7.99 and $39.99 are what the paywall shows today. If you want other
prices, say so before this step, and Claude changes the paywall to match.

### Part D. RevenueCat account and project (Tariq, about 10 min)

1. Open https://app.revenuecat.com/signup and create the account with the business email. Free until $2,500 a month in sales (RevenueCat's stated terms; read the pricing page when you sign up).
2. **Create new project**. Name: `SnapCal`.
3. **Apps** > **New** > **Play Store**. App name: `SnapCal Android`. Package name: `com.xionprotech.snapcal`. Save.

### Part E. Let RevenueCat read Play purchases (Tariq, about 15 min, then a wait)

This is the long one. RevenueCat's own page has screenshots:
https://www.revenuecat.com/docs/service-credentials/creating-play-service-credentials

1. Open https://console.cloud.google.com/cloudshelleditor. Pick or create a project named `snapcal`.
2. Create a file named `credentials.sh`. Paste RevenueCat's script from the page above (the "Automated Setup Script" tab).
3. In the script, set `PROJECT_ID` to the project ID shown under Project Overview.
4. In the terminal at the bottom, type `bash credentials.sh` and press Enter.
5. In the file list, right-click `revenuecat-key.json` > **Download**. Then type `rm ~/revenuecat-key.json` in the terminal.
6. Play Console > **Users and permissions** > **Invite new users**. Email: the `client_email` line inside the file you downloaded.
7. Under **App permissions**, add SnapCal. Under **Account permissions**, tick these four:
   - View app information and download bulk reports (read-only)
   - View financial data, orders, and cancellation survey responses
   - Manage orders and subscriptions
   - Manage store presence
8. **Invite user**.
9. RevenueCat > **Apps** > SnapCal Android > **Service Account Credentials JSON**: drop the file in. Save.
10. Delete the file from Downloads.

RevenueCat says the link can take up to 36 hours to go green. Their shortcut: in Play,
edit the description of the subscription, save, then change it back.

### Part F. Products, access and offering in RevenueCat (Tariq, about 10 min)

1. **Product catalog** > **Products** > **New** (or **Import**). Pick SnapCal Android. Add `snapcal_premium:monthly` and `snapcal_premium:annual`.
2. **Entitlements** > **New**. Identifier: `premium` (lower case, exactly). Attach both products.
3. **Offerings** > **New**. Identifier: `default`. Make it the current offering.
4. Inside it, add package **Monthly** (it shows as `$rc_monthly`) and attach the monthly product. Add package **Annual** (`$rc_annual`) and attach the annual product.

### Part G. The three keys (Tariq copies, about 5 min)

RevenueCat > **API keys**.

1. **Public Android key** (starts `goog_`). This one is safe to share. Paste it to Claude in chat. Claude puts it in `billing.src.js`.
2. **Secret key**: click **New secret key**, name `snapcal-server`, version 1. It starts `sk_`. Do NOT paste it in chat.
3. Open https://dashboard.render.com > the SnapCal service > **Environment** > **Add environment variable**. Key: `REVENUECAT_SECRET_KEY`. Value: the `sk_` key. **Save changes**. Render restarts the server by itself.
4. Tell Claude "keys placed".

### Part H. Test (Claude, then one tap from Tariq)

1. Claude puts the `goog_` key in, rebuilds, gives you a new file. You upload it to Internal testing the same way as Part B.
2. You install from the Internal testing link on an Android phone signed in with the tester Gmail.
3. Claude gives you a way to see the paywall on that phone (testers skip it today). You tap **Start Annual**. Google shows "Test card, always approves". No money moves.
4. Claude checks three things and reports: RevenueCat shows the purchase, the server answers "paid" for that phone, and the daily limits lift.

Billing stays off for the real testers until you say go (plan step 6).

## What Claude does without asking

- Re-sync and rebuild the native Android app from the live page; check the build tools on this computer.
- Put the `goog_` key in once you paste it; rebuild.
- Run the test in Part H and the SnapCal gate.
- Read the paying-user count from RevenueCat into `apps/SNAPCAL_LANE_NUMBER.json` once the key is on Render.

## What only Tariq can do

Accounts (Play, RevenueCat, Google Cloud), the $25 fee, bank details, the secret key on Render, uploads to Play, and the go to turn billing on.

## Not known yet

- Whether a Play developer account for XIONPROTECH LLC already exists. Step A1 shows it.
- Whether the native build compiles cleanly once the tools are installed. It has not been built since July.
- Apple: not started. Needs the $99 a year account.
