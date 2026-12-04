package com.wordhse.flow;

import android.app.Activity;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.ValueCallback;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.view.View;
import android.view.WindowInsets;
import android.view.inputmethod.InputMethodManager;

import java.util.Locale;

public class MainActivity extends Activity {

    private WebView web;
    private SharedPreferences prefs;
    private TextToSpeech tts;
    private boolean ttsReady = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);

        web.setBackgroundColor(Color.parseColor("#0E0B09"));
        web.setWebViewClient(new WebViewClient());
        web.setWebChromeClient(new WebChromeClient());

        tts = new TextToSpeech(this, new TextToSpeech.OnInitListener() {
            @Override
            public void onInit(int status) {
                if (status == TextToSpeech.SUCCESS && tts != null) {
                    int r = tts.setLanguage(Locale.US);
                    ttsReady = (r != TextToSpeech.LANG_MISSING_DATA && r != TextToSpeech.LANG_NOT_SUPPORTED);
                    tts.setSpeechRate(0.92f);
                }
            }
        });

        web.addJavascriptInterface(new Bridge(), "NativeTTS");
        web.addJavascriptInterface(new Store(), "NativeStore");

        setContentView(web);
        hookKeyboardInsets();
        web.loadUrl("file:///android_asset/index.html");
    }

    /* 输入法高度只在真正变化时回传：键盘动画期间系统会连发很多次 insets，
       每一帧都 evaluateJavascript 会让搜索框/输入框看起来卡一下。 */
    private int lastImeH = -1;

    /* 把输入法高度实时告诉页面：键盘收起时页面立刻恢复，不会一直缩着 */
    private void hookKeyboardInsets() {
        try {
            final View decor = getWindow().getDecorView();
            decor.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
                @Override public WindowInsets onApplyWindowInsets(View v, WindowInsets insets) {
                    int ime = 0;
                    try {
                        if (Build.VERSION.SDK_INT >= 30) {
                            ime = insets.getInsets(WindowInsets.Type.ime()).bottom;
                        } else {
                            ime = insets.getSystemWindowInsetBottom();
                        }
                    } catch (Throwable ignored) {}
                    final int h = Math.round(ime / getResources().getDisplayMetrics().density);
                    if (h == lastImeH) {
                        try { return v.onApplyWindowInsets(insets); } catch (Throwable t) { return insets; }
                    }
                    lastImeH = h;
                    if (web != null) {
                        web.post(new Runnable() {
                            @Override public void run() {
                                try {
                                    if (web != null) web.evaluateJavascript("window.__kb&&window.__kb(" + h + ")", null);
                                } catch (Throwable ignored) {}
                            }
                        });
                    }
                    try { return v.onApplyWindowInsets(insets); } catch (Throwable t) { return insets; }
                }
            });
            decor.requestApplyInsets();
        } catch (Throwable ignored) {}
    }

    public class Store {
        private SharedPreferences p() {
            if (prefs == null) prefs = getSharedPreferences("wordflow", MODE_PRIVATE);
            return prefs;
        }

        @JavascriptInterface
        public String getItem(String k) {
            try { return p().getString(k, null); } catch (Exception e) { return null; }
        }

        @JavascriptInterface
        public void setItem(String k, String v) {
            try { p().edit().putString(k, v).apply(); } catch (Exception ignored) {}
        }

        @JavascriptInterface
        public void removeItem(String k) {
            try { p().edit().remove(k).apply(); } catch (Exception ignored) {}
        }

        @JavascriptInterface
        public void hideKeyboard() {
            try {
                runOnUiThread(new Runnable() {
                    @Override public void run() {
                        try {
                            InputMethodManager imm = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
                            if (imm != null && web != null) {
                                imm.hideSoftInputFromWindow(web.getWindowToken(), 0);
                            }
                            if (web != null) web.clearFocus();
                        } catch (Exception ignored) {}
                    }
                });
            } catch (Exception ignored) {}
        }
    }

    @Override
    public void onBackPressed() {
        if (web == null) {
            finish();
            return;
        }
        /* 先问页面：弹层/确认框开着就关掉它，别退到上一页 */
        try {
            web.evaluateJavascript(
                "(function(){try{return (window.__handleBack&&window.__handleBack())?'1':'0'}catch(e){return '0'}})()",
                new ValueCallback<String>() {
                    @Override
                    public void onReceiveValue(String v) {
                        if (v != null && v.indexOf('1') >= 0) return;
                        if (web != null && web.canGoBack()) {
                            web.goBack();
                        } else {
                            finish();
                        }
                    }
                });
        } catch (Exception e) {
            if (web != null && web.canGoBack()) web.goBack();
            else finish();
        }
    }

    @Override
    protected void onDestroy() {
        if (tts != null) {
            try { tts.stop(); tts.shutdown(); } catch (Exception ignored) {}
            tts = null;
        }
        if (web != null) {
            web.removeJavascriptInterface("NativeTTS");
            web.removeJavascriptInterface("NativeStore");
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }

    public class Bridge {
        @JavascriptInterface
        public void speak(String text) {
            if (tts == null || !ttsReady || text == null) return;
            tts.stop();
            tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, "word");
        }

        @JavascriptInterface
        public boolean available() {
            return tts != null && ttsReady;
        }
    }
}
