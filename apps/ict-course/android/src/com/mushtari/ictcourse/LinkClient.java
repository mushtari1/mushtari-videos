package com.mushtari.ictcourse;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** Keeps the course inside the app; web links (Instagram etc.) open in the phone's browser or app. */
public class LinkClient extends WebViewClient {
    private final Activity act;
    public LinkClient(Activity act) { this.act = act; }

    @Override
    public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
        Uri u = r.getUrl();
        if ("file".equals(u.getScheme())) return false;
        try { act.startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception e) { }
        return true;
    }
}
