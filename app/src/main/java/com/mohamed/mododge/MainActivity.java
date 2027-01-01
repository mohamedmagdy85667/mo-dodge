package com.mohamed.mododge;

import android.app.Activity;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.content.Intent;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.Uri;

public class MainActivity extends Activity {
    private WebView webView;
    private android.webkit.ValueCallback<Uri[]> uploadCallback;
    private static final int FILE_CHOOSER_REQUEST = 1001;
    private static final String ONLINE_URL = "https://mo-dodge.pages.dev";
    private String pendingAuthCallback;
    private boolean pageReady = false;

    private boolean hasInternet() {
        ConnectivityManager cm = (ConnectivityManager) getSystemService(CONNECTIVITY_SERVICE);
        if (cm == null) return false;
        Network network = cm.getActiveNetwork();
        if (network == null) return false;
        NetworkCapabilities caps = cm.getNetworkCapabilities(network);
        return caps != null && caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
                && caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED);
    }

    private void loadApp() {
        if (webView == null) return;
        if (hasInternet()) webView.loadUrl(ONLINE_URL);
        else webView.loadUrl("file:///android_asset/index.html");
    }

    private void deliverAuthCallback(String callbackUrl) {
        if (webView == null || !pageReady) { pendingAuthCallback = callbackUrl; return; }
        webView.post(() -> webView.evaluateJavascript(
                "if (typeof window.handleMododgeAuthCallback === 'function') {" +
                        "window.handleMododgeAuthCallback(" +
                        org.json.JSONObject.quote(callbackUrl) + ");" +
                        "} else { window.__pendingMododgeAuthCallback = " +
                        org.json.JSONObject.quote(callbackUrl) + "; }", null));
    }

    private void handleDeepLink(Intent intent) {
        if (intent == null || intent.getData() == null) return;
        Uri uri = intent.getData();
        if ("mododge".equals(uri.getScheme()) && "login-callback".equals(uri.getHost())) {
            pendingAuthCallback = uri.toString();
            if (pageReady && hasInternet()) {
                String callback = pendingAuthCallback;
                pendingAuthCallback = null;
                deliverAuthCallback(callback);
            }
        }
    }

    public class AndroidBridge {
        @JavascriptInterface
        public void openAuthUrl(String rawUrl) {
            runOnUiThread(() -> {
                try {
                    Uri uri = Uri.parse(rawUrl);
                    if (!"https".equals(uri.getScheme())
                            || !"uvoblheqqmozeyztqiyl.supabase.co".equals(uri.getHost())
                            || !"/auth/v1/authorize".equals(uri.getPath())) {
                        return;
                    }
                    startActivity(new Intent(Intent.ACTION_VIEW, uri));
                } catch (Exception ignored) { }
            });
        }
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(android.graphics.Color.rgb(7, 9, 13));
        getWindow().setNavigationBarColor(android.graphics.Color.BLACK);
        webView = new WebView(this);
        webView.setBackgroundColor(android.graphics.Color.rgb(7, 9, 13));
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setMediaPlaybackRequiresUserGesture(true);
        settings.setCacheMode(WebSettings.LOAD_DEFAULT);
        webView.addJavascriptInterface(new AndroidBridge(), "AndroidApp");
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                pageReady = true;
                if (pendingAuthCallback != null && hasInternet()) {
                    String callback = pendingAuthCallback;
                    pendingAuthCallback = null;
                    deliverAuthCallback(callback);
                }
            }
        });
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView view, android.webkit.ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (uploadCallback != null) uploadCallback.onReceiveValue(null);
                uploadCallback = callback;
                Intent intent = params.createIntent();
                try {
                    startActivityForResult(intent, FILE_CHOOSER_REQUEST);
                    return true;
                } catch (Exception e) {
                    uploadCallback = null;
                    return false;
                }
            }
        });
        setContentView(webView);
        handleDeepLink(getIntent());
        loadApp();
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        handleDeepLink(intent);
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (webView != null && hasInternet() && webView.getUrl() != null
                && webView.getUrl().startsWith("file:")) loadApp();
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == FILE_CHOOSER_REQUEST && uploadCallback != null) {
            Uri[] results = WebChromeClient.FileChooserParams.parseResult(resultCode, data);
            uploadCallback.onReceiveValue(results);
            uploadCallback = null;
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack();
        else super.onBackPressed();
    }

    @Override
    protected void onDestroy() {
        if (webView != null) webView.destroy();
        super.onDestroy();
    }
}
