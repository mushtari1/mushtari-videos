package com.mushtari.hisaab;

import android.app.Activity;
import android.content.Intent;
import android.webkit.JavascriptInterface;

/** Lets the page send reports and backups to WhatsApp, email etc. (window.Android.share). */
public class Bridge {
    private final Activity act;
    public Bridge(Activity act) { this.act = act; }

    @JavascriptInterface
    public void share(String text) {
        Intent i = new Intent(Intent.ACTION_SEND);
        i.setType("text/plain");
        i.putExtra(Intent.EXTRA_TEXT, text);
        act.startActivity(Intent.createChooser(i, "Bhejein"));
    }
}
