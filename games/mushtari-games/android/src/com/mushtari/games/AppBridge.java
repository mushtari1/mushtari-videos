package com.mushtari.games;

import android.app.Activity;
import android.webkit.JavascriptInterface;

/** window.MGApp in the page. orient("land") while Super Mushtari (a landscape game) is open, orient("port") after it. */
public class AppBridge {
    private final Activity act;

    public AppBridge(Activity a) { act = a; }

    @JavascriptInterface
    public void orient(String o) { act.runOnUiThread(new OrientTask(act, "land".equals(o))); }
}
