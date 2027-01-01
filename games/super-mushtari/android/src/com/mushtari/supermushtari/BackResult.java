package com.mushtari.supermushtari;

import android.app.Activity;
import android.webkit.ValueCallback;

/** Answer of SM.back() in the page: "true" means the game used the back press (pause or close a menu); otherwise the app closes. */
@SuppressWarnings("rawtypes")
public class BackResult implements ValueCallback {
    private final Activity act;

    public BackResult(Activity a) { act = a; }

    @Override
    public void onReceiveValue(Object v) { if (!"true".equals(String.valueOf(v))) act.finish(); }
}
