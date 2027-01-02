package com.mushtari.games;

import android.app.Activity;
import android.webkit.ValueCallback;

/** Answer of window.__hubBack() in the page: "true" means the page used the back press (pause a game, go to the menu,
    close a panel, or Super Mushtari used it); otherwise (on the menu) the app closes. */
@SuppressWarnings("rawtypes")
public class BackResult implements ValueCallback {
    private final Activity act;

    public BackResult(Activity a) { act = a; }

    @Override
    public void onReceiveValue(Object v) { if (!"true".equals(String.valueOf(v))) act.finish(); }
}
