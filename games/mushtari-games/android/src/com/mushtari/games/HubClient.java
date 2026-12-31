package com.mushtari.games;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** Keeps the games (file:// pages) inside the app. Web links, and the update .apk, open in the phone's browser,
    so the browser downloads the new APK and Android installs it as an update (scores in localStorage stay). */
public class HubClient extends WebViewClient {
    private final Activity act;
    public HubClient(Activity a) { act = a; }

    private boolean external(String url) {
        if (url == null) return false;
        String u = url.toLowerCase();
        if (u.startsWith("file:") || u.startsWith("about:") || u.startsWith("data:") || u.startsWith("javascript:")) return false;
        if (u.startsWith("http:") || u.startsWith("https:") || u.endsWith(".apk")) {
            try {
                Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                act.startActivity(i);
            } catch (Exception e) { /* no browser: stay in the app */ }
            return true;
        }
        return false;
    }

    @Override
    @SuppressWarnings("deprecation")
    public boolean shouldOverrideUrlLoading(WebView v, String url) { return external(url); }

    @Override
    public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req) { return external(req.getUrl().toString()); }
}
