// SPDX-License-Identifier: GPL-3.0-only; Copyright (C) 2026 ASDYYU
package com.lingyifusu.wheel;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;

public class MainActivity extends Activity {
    private static final String APP_HOST = "appassets.local";
    private WebView webView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        webView = new WebView(this);
        webView.setBackgroundColor(Color.rgb(16, 16, 18));
        setContentView(webView);

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setSupportZoom(false);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setCacheMode(WebSettings.LOAD_NO_CACHE);
        if (android.os.Build.VERSION.SDK_INT >= 21) {
            settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        }

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                if (request != null && request.getUrl() != null
                        && APP_HOST.equals(request.getUrl().getHost())) {
                    return serveAsset(request);
                }
                return super.shouldInterceptRequest(view, request);
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, String url) {
                return url == null || !url.startsWith("https://" + APP_HOST + "/");
            }
        });
        webView.setWebChromeClient(new WebChromeClient());
        webView.loadUrl("https://" + APP_HOST + "/index.html");
    }

    private WebResourceResponse serveAsset(WebResourceRequest request) {
        try {
            String path = request.getUrl().getPath();
            if (path == null || path.isEmpty() || "/".equals(path)) {
                path = "/index.html";
            }
            if (path.contains("..")) {
                return errorResponse(404, "Not Found");
            }
            String asset = path.startsWith("/") ? path.substring(1) : path;
            if (asset.isEmpty()) {
                asset = "index.html";
            }
            byte[] data = readAll(getAssets().open(asset));
            String mime = mimeOf(asset);
            String encoding = isText(mime) ? "utf-8" : null;
            Map<String, String> headers = new HashMap<String, String>();
            headers.put("Accept-Ranges", "bytes");
            headers.put("Content-Length", String.valueOf(data.length));

            String range = null;
            Map<String, String> requestHeaders = request.getRequestHeaders();
            if (requestHeaders != null) {
                for (Map.Entry<String, String> entry : requestHeaders.entrySet()) {
                    if ("range".equalsIgnoreCase(entry.getKey())) {
                        range = entry.getValue();
                        break;
                    }
                }
            }
            if (range != null && range.startsWith("bytes=") && data.length > 0) {
                String spec = range.substring(6).trim();
                int comma = spec.indexOf(',');
                if (comma >= 0) {
                    spec = spec.substring(0, comma);
                }
                String[] parts = spec.split("-", -1);
                int start = 0;
                int end = data.length - 1;
                if (parts.length == 2) {
                    if (parts[0].isEmpty()) {
                        int suffix = Integer.parseInt(parts[1]);
                        start = Math.max(0, data.length - suffix);
                    } else {
                        start = Integer.parseInt(parts[0]);
                        if (!parts[1].isEmpty()) {
                            end = Integer.parseInt(parts[1]);
                        }
                    }
                }
                if (start < 0 || start >= data.length || end < start) {
                    Map<String, String> h = new HashMap<String, String>();
                    h.put("Content-Range", "bytes */" + data.length);
                    h.put("Content-Length", "0");
                    return new WebResourceResponse(mime, encoding, 416,
                            "Range Not Satisfiable", h, new ByteArrayInputStream(new byte[0]));
                }
                end = Math.min(end, data.length - 1);
                byte[] slice = Arrays.copyOfRange(data, start, end + 1);
                Map<String, String> h = new HashMap<String, String>(headers);
                h.put("Content-Range", "bytes " + start + "-" + end + "/" + data.length);
                h.put("Content-Length", String.valueOf(slice.length));
                return new WebResourceResponse(mime, encoding, 206,
                        "Partial Content", h, new ByteArrayInputStream(slice));
            }
            return new WebResourceResponse(mime, encoding, 200, "OK", headers,
                    new ByteArrayInputStream(data));
        } catch (Exception e) {
            return errorResponse(404, "Not Found");
        }
    }

    private WebResourceResponse errorResponse(int code, String reason) {
        Map<String, String> headers = new HashMap<String, String>();
        headers.put("Content-Length", "0");
        return new WebResourceResponse("text/plain", "utf-8", code, reason, headers,
                new ByteArrayInputStream(new byte[0]));
    }

    private static boolean isText(String mime) {
        return mime.startsWith("text/") || mime.contains("javascript") || mime.contains("json");
    }

    private static String mimeOf(String name) {
        String n = name.toLowerCase(java.util.Locale.US);
        if (n.endsWith(".html") || n.endsWith(".htm")) return "text/html";
        if (n.endsWith(".js")) return "application/javascript";
        if (n.endsWith(".css")) return "text/css";
        if (n.endsWith(".png")) return "image/png";
        if (n.endsWith(".jpg") || n.endsWith(".jpeg")) return "image/jpeg";
        if (n.endsWith(".m4a")) return "audio/mp4";
        if (n.endsWith(".ogg")) return "audio/ogg";
        if (n.endsWith(".mp3")) return "audio/mpeg";
        return "application/octet-stream";
    }

    private static byte[] readAll(InputStream in) throws Exception {
        try {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) != -1) {
                out.write(buf, 0, n);
            }
            return out.toByteArray();
        } finally {
            try { in.close(); } catch (Exception ignored) {}
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }

    @Override
    protected void onDestroy() {
        if (webView != null) {
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }
}
