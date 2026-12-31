package com.mushtari.karachi;

import android.content.Intent;
import android.net.Uri;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** Opens web links and .apk downloads (the update banner) in the browser; the game's own file:// pages stay in the WebView. */
public class LinkClient extends WebViewClient {
    @Override
    @SuppressWarnings("deprecation")
    public boolean shouldOverrideUrlLoading(WebView view, String url) {
        if (url == null) return false;
        String u = url.toLowerCase();
        if (u.startsWith("http://") || u.startsWith("https://") || u.endsWith(".apk")) {
            try {
                Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                view.getContext().startActivity(i);
            } catch (Exception e) {
                // no browser: ignore
            }
            return true;
        }
        return false;
    }
}
