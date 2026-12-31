package com.mushtari.dangal;

import android.content.Intent;
import android.net.Uri;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** Keeps the game inside the app, but opens web links and the update .apk in the phone's browser. */
public class LinkClient extends WebViewClient {
    @Override
    public boolean shouldOverrideUrlLoading(WebView view, String url) {
        return openOutside(view, url);
    }

    @Override
    public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
        return openOutside(view, req.getUrl().toString());
    }

    private boolean openOutside(WebView view, String url) {
        if (url == null) return false;
        String u = url.toLowerCase();
        if (u.startsWith("http://") || u.startsWith("https://") || u.endsWith(".apk")) {
            try {
                Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                view.getContext().startActivity(i);
            } catch (Exception e) {
                // no browser on this phone: stay in the game
            }
            return true;
        }
        return false;
    }
}
