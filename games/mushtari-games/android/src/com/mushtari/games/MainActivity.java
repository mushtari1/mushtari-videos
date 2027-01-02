package com.mushtari.games;

import android.app.Activity;
import android.graphics.Color;
import android.media.AudioManager;
import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.webkit.WebSettings;
import android.webkit.WebView;

/** Mushtari Games: all the games (and three.js for Gola Daud) are in assets/ and run offline, full screen, portrait. */
public class MainActivity extends Activity {
    private WebView web;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        setVolumeControlStream(AudioManager.STREAM_MUSIC); // the phone volume buttons change the game (media) volume, not the ringer
        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#05070D"));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);              // best score, quality, theme and sound switches are kept in localStorage
        s.setMediaPlaybackRequiresUserGesture(false); // lets WebAudio start without waiting for a "real" gesture
        int vc = 0;
        try { vc = getPackageManager().getPackageInfo(getPackageName(), 0).versionCode; } catch (Exception e) { vc = 0; }
        // the page hides its "Download APK" button inside the app, and compares MGVC with version.json for the update banner
        s.setUserAgentString(s.getUserAgentString() + " MushtariApp/1.8 MGVC/" + vc);
        web.setWebViewClient(new HubClient(this)); // http(s) and .apk links open in the browser
        web.addJavascriptInterface(new AppBridge(this), "MGApp"); // only our own file:// pages load here (HubClient)
        setContentView(web);
        hideBars();
        web.loadUrl("file:///android_asset/index.html");
    }

    private void hideBars() {
        web.setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }

    @Override
    public void onWindowFocusChanged(boolean focus) { super.onWindowFocusChanged(focus); if (focus) hideBars(); }

    /** Back: the page decides (pause a game, go to the menu, or let Super Mushtari handle it); on the menu the app closes. */
    @Override
    @SuppressWarnings({"deprecation", "unchecked"})
    public void onBackPressed() {
        web.evaluateJavascript("(window.__hubBack)?__hubBack():false", new BackResult(this));
    }

    @Override
    protected void onPause() { super.onPause(); web.onPause(); }

    @Override
    protected void onResume() { super.onResume(); web.onResume(); }
}
