package com.mushtari.hisaab;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.json.JSONObject;

/** Hisaab Kitab: the whole app is assets/index.html; data stays in the phone's WebView storage. */
public class MainActivity extends Activity {
    private WebView web;
    private ValueCallback<Uri[]> pick;
    private static final int PICK = 7;
    // Self-update of the page (user 2026-12-20: "jisne install ki wahan update khud chali jaye"):
    // the whole app is one HTML page. On every open the app checks mushtaritrader.com/accounts/version.json in the
    // background; if "web" is newer it downloads the new page into the phone and shows it from the next open.
    // It is loaded with the same base URL as the bundled page, so the saved hisaab (localStorage) stays the same.
    private static final String VERSION_URL = "https://mushtaritrader.com/accounts/version.json";
    private static final String BASE = "file:///android_asset/index.html";
    private volatile boolean freshPage = false;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.parseColor("#0B0B0B"));
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);   // all entries are kept in localStorage
        web.addJavascriptInterface(new Bridge(this), "Android");
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                Uri u = r.getUrl();
                if ("file".equals(u.getScheme())) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception e) { }
                return true;   // WhatsApp and other links open outside the app
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (pick != null) pick.onReceiveValue(null);
                pick = cb;
                Intent i = new Intent(Intent.ACTION_GET_CONTENT);
                i.addCategory(Intent.CATEGORY_OPENABLE);
                i.setType("*/*");
                try { startActivityForResult(Intent.createChooser(i, "Backup file"), PICK); }
                catch (Exception e) { pick = null; return false; }
                return true;   // restore a backup file
            }
        });
        // Android 15+ draws apps edge to edge: keep the page clear of the status bar, nav bar and keyboard
        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Color.parseColor("#0B0B0B"));
        root.addView(web);
        root.setOnApplyWindowInsetsListener(new android.view.View.OnApplyWindowInsetsListener() {
            @Override
            public android.view.WindowInsets onApplyWindowInsets(android.view.View v, android.view.WindowInsets ins) {
                v.setPadding(ins.getSystemWindowInsetLeft(), ins.getSystemWindowInsetTop(), ins.getSystemWindowInsetRight(), ins.getSystemWindowInsetBottom());
                return ins.consumeSystemWindowInsets();
            }
        });
        setContentView(root);
        if (state != null) web.restoreState(state); else loadPage();
        checkForUpdate();
    }

    private File pageFile() { return new File(getFilesDir(), "web.html"); }
    private int savedWeb() { return getSharedPreferences("upd", MODE_PRIVATE).getInt("web", 0); }

    private static String readAll(InputStream in) throws Exception {
        ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[16384]; int n;
        while ((n = in.read(buf)) > 0) b.write(buf, 0, n);
        in.close(); return b.toString("UTF-8");
    }

    /** WEB_CODE written in a page ("const WEB_CODE=7;"), 0 if missing. */
    private static int webCodeOf(String html) {
        Matcher m = Pattern.compile("const WEB_CODE=(\\d+);").matcher(html);
        return m.find() ? Integer.parseInt(m.group(1)) : 0;
    }

    private int bundledWeb() {
        try { return webCodeOf(readAll(getAssets().open("index.html"))); } catch (Exception e) { return 0; }
    }

    /** Shows the downloaded page if it is newer than the one inside the APK, else the bundled page. */
    private void loadPage() {
        File f = pageFile();
        if (f.exists() && savedWeb() > bundledWeb()) {
            try { web.loadDataWithBaseURL(BASE, readAll(new FileInputStream(f)), "text/html", "UTF-8", null); return; }
            catch (Exception e) { }
        }
        web.loadUrl(BASE);
    }

    private void checkForUpdate() {
        new Thread(new Runnable() { public void run() {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(VERSION_URL + "?t=" + System.currentTimeMillis()).openConnection();
                c.setConnectTimeout(8000); c.setReadTimeout(8000); c.setUseCaches(false);
                JSONObject v = new JSONObject(readAll(c.getInputStream()));
                int w = v.optInt("web", 0); String url = v.optString("web_url", "");
                if (w <= Math.max(savedWeb(), bundledWeb()) || !url.startsWith("https://mushtaritrader.com/")) return;
                HttpURLConnection d = (HttpURLConnection) new URL(url + "?v=" + w).openConnection();
                d.setConnectTimeout(10000); d.setReadTimeout(20000); d.setUseCaches(false);
                String html = readAll(d.getInputStream());
                // only a complete Mushtari Accounts page of exactly that version is kept
                if (d.getResponseCode() != 200 || html.length() < 50000 || !html.contains("Mushtari Accounts") || webCodeOf(html) != w) return;
                File tmp = new File(getFilesDir(), "web.tmp");
                FileOutputStream o = new FileOutputStream(tmp); o.write(html.getBytes("UTF-8")); o.close();
                if (!tmp.renameTo(pageFile())) return;
                getSharedPreferences("upd", MODE_PRIVATE).edit().putInt("web", w).apply();
                freshPage = true;
            } catch (Exception e) { }
        }}).start();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (freshPage) {   // a newer page arrived while the app was open: show it when the user comes back
            freshPage = false;
            loadPage();
            Toast.makeText(this, "Mushtari Accounts update ho gayi ✔", Toast.LENGTH_LONG).show();
        }
    }

    @Override
    protected void onStop() { super.onStop(); checkForUpdate(); }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        if (req == PICK && pick != null) {
            Uri u = (res == RESULT_OK && data != null) ? data.getData() : null;
            pick.onReceiveValue(u == null ? null : new Uri[]{u});
            pick = null;
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); web.saveState(out); }

    @Override
    public void onBackPressed() { if (web.canGoBack()) web.goBack(); else super.onBackPressed(); }
}
