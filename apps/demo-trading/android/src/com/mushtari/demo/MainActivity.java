package com.mushtari.demo;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

/**
 * Mushtari Demo Trading: shows https://mushtaritrader.com/simulator/ (practice trading with demo money,
 * no real money). The simulator lives on the website, so updates reach every phone without a new APK.
 */
public class MainActivity extends Activity {
    private static final String HOME = "https://mushtaritrader.com/simulator/?app=1";
    private WebView web;
    private FrameLayout root;
    private View fullView;
    private WebChromeClient.CustomViewCallback fullCb;
    private WebChromeClient chrome;

    public class Bridge {
        @JavascriptInterface public void openYouTube(final String url) {
            runOnUiThread(new Runnable() { public void run() { openOutside(Uri.parse(url)); } });
        }
    }

    private void openOutside(Uri u) {
        try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception e) { }
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.parseColor("#0B0B0B"));
        
        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#0B0B0B"));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                String h = u.getHost() == null ? "" : u.getHost();
                if (h.endsWith("mushtaritrader.com") && u.getPath() != null && u.getPath().startsWith("/simulator")) return false;
                openOutside(u);   // other links open in the browser
                return true;
            }
            @Override
            public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (r.isForMainFrame()) v.loadDataWithBaseURL(null,
                    "<html><body style='background:#0b0b0b;color:#f3d77a;font-family:sans-serif;text-align:center;padding-top:30vh'>"
                    + "<h2>MUSHTARI DEMO TRADING</h2><p style='color:#ddd'>Internet nahi mila. Wi-Fi ya data check karein.</p>"
                    + "<button autofocus onclick=\"location.href='" + HOME + "'\" style='font-size:18px;padding:12px 26px;border-radius:24px;border:0;background:#d4af37'>Dobara koshish</button></body></html>",
                    "text/html", "utf-8", null);
            }
        });
        chrome = new WebChromeClient() {
            @Override
            public void onShowCustomView(View view, CustomViewCallback cb) {
                if (fullView != null) { cb.onCustomViewHidden(); return; }
                fullView = view; fullCb = cb;
                root.addView(view, new FrameLayout.LayoutParams(-1, -1));
                web.setVisibility(View.GONE);
                getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
            }
            @Override
            public void onHideCustomView() {
                if (fullView == null) return;
                root.removeView(fullView); fullView = null;
                web.setVisibility(View.VISIBLE);
                getWindow().getDecorView().setSystemUiVisibility(0);
                if (fullCb != null) fullCb.onCustomViewHidden();
                fullCb = null;
            }
        };
        web.setWebChromeClient(chrome);
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.parseColor("#0B0B0B"));
        root.addView(web);
        root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
            @Override
            public android.view.WindowInsets onApplyWindowInsets(View v, android.view.WindowInsets ins) {
                if (fullView == null) v.setPadding(ins.getSystemWindowInsetLeft(), ins.getSystemWindowInsetTop(), ins.getSystemWindowInsetRight(), ins.getSystemWindowInsetBottom());
                else v.setPadding(0, 0, 0, 0);
                return ins.consumeSystemWindowInsets();
            }
        });
        setContentView(root);
        if (state != null) web.restoreState(state); else web.loadUrl(HOME);
    }

    @Override protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); web.saveState(out); }
    @Override protected void onPause() { super.onPause(); web.onPause(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); }

    @Override
    public boolean onKeyDown(int code, KeyEvent e) {
        if (code == KeyEvent.KEYCODE_BACK) {
            if (fullView != null) { chrome.onHideCustomView(); return true; }
            if (web.canGoBack()) { web.goBack(); return true; }
        }
        return super.onKeyDown(code, e);
    }
}
