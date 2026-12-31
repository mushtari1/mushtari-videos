package com.mushtari.racer;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** Keeps file:// pages in the WebView; opens web links and .apk downloads in the phone's browser. Top-level class (no inner/anonymous classes for d8). */
public class LinkClient extends WebViewClient {
    private final Activity act;

    public LinkClient(Activity act) { this.act = act; }

    private boolean open(String url) {
        if (url == null) return false;
        String u = url.toLowerCase();
        if (u.startsWith("http://") || u.startsWith("https://") || u.endsWith(".apk")) {
            if (u.startsWith("file:")) return false;
            try { act.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); } catch (Exception e) { /* no browser */ }
            return true;
        }
        return false;
    }

    @Override
    @SuppressWarnings("deprecation")
    public boolean shouldOverrideUrlLoading(WebView view, String url) { return open(url); }

    @Override
    public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) { return open(req.getUrl().toString()); }
}
