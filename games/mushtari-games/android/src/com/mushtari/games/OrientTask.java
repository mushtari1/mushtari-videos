package com.mushtari.games;

import android.app.Activity;
import android.content.pm.ActivityInfo;

/** Sets the screen orientation on the UI thread (top-level class: d8 34.0.0 crashes on inner/anonymous classes here). */
public class OrientTask implements Runnable {
    private final Activity act;
    private final boolean land;

    public OrientTask(Activity a, boolean landscape) { act = a; land = landscape; }

    @Override
    public void run() {
        act.setRequestedOrientation(land ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE : ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT);
    }
}
