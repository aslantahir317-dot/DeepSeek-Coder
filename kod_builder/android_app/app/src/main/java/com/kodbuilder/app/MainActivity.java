package com.kodbuilder.app;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.view.Gravity;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONArray;
import org.json.JSONObject;

public class MainActivity extends Activity {
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private EditText localUrl, cloudUrl, cloudKey, prompt;
    private TextView output, modeInfo;
    private Button send, localMode, cloudMode;
    private boolean useCloud = false;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(12, 15, 30));
        getWindow().setNavigationBarColor(Color.rgb(12, 15, 30));
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(18, 20, 18, 14);
        root.setBackgroundColor(Color.rgb(12, 15, 30));

        TextView title = new TextView(this);
        title.setText("KOD BUILDER");
        title.setTextColor(Color.WHITE);
        title.setTextSize(25);
        title.setPadding(0, 0, 0, 5);
        root.addView(title);

        TextView subtitle = new TextView(this);
        subtitle.setText("DeepSeek destekli uygulama oluşturucu");
        subtitle.setTextColor(Color.LTGRAY);
        root.addView(subtitle);

        LinearLayout modes = new LinearLayout(this);
        modes.setOrientation(LinearLayout.HORIZONTAL);
        localMode = new Button(this);
        localMode.setText("TELEFON");
        cloudMode = new Button(this);
        cloudMode.setText("BULUT");
        modes.addView(localMode, new LinearLayout.LayoutParams(0, -2, 1));
        modes.addView(cloudMode, new LinearLayout.LayoutParams(0, -2, 1));
        root.addView(modes);

        modeInfo = new TextView(this);
        modeInfo.setTextColor(Color.rgb(160, 200, 255));
        modeInfo.setPadding(0, 4, 0, 4);
        root.addView(modeInfo);

        localUrl = field("Telefon Termux adresi", "http://127.0.0.1:8081/v1/chat/completions");
        cloudUrl = field("Bulut API adresi (HTTPS)", "");
        cloudKey = field("Bulut API anahtarı (sunucu ayarladıysa)", "");
        cloudKey.setInputType(129);
        prompt = field("Ne yapmak istiyorsun? Ayrıntıları yaz...", "");
        prompt.setSingleLine(false);
        prompt.setMinLines(4);
        prompt.setGravity(Gravity.TOP);
        root.addView(localUrl);
        root.addView(cloudUrl);
        root.addView(cloudKey);
        root.addView(prompt);

        send = new Button(this);
        send.setText("KOD'A GÖNDER");
        root.addView(send);

        output = new TextView(this);
        output.setTextColor(Color.WHITE);
        output.setTextSize(15);
        output.setPadding(0, 14, 0, 10);
        ScrollView scroll = new ScrollView(this);
        scroll.addView(output);
        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
        setContentView(root);

        localMode.setOnClickListener(v -> setMode(false));
        cloudMode.setOnClickListener(v -> setMode(true));
        send.setOnClickListener(v -> sendPrompt());
        setMode(false);
    }

    private EditText field(String hint, String value) {
        EditText e = new EditText(this);
        e.setHint(hint);
        e.setText(value);
        e.setTextColor(Color.WHITE);
        e.setHintTextColor(Color.GRAY);
        e.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(90, 110, 160)));
        return e;
    }

    private void setMode(boolean cloud) {
        useCloud = cloud;
        localUrl.setVisibility(cloud ? android.view.View.GONE : android.view.View.VISIBLE);
        cloudUrl.setVisibility(cloud ? android.view.View.VISIBLE : android.view.View.GONE);
        cloudKey.setVisibility(cloud ? android.view.View.VISIBLE : android.view.View.GONE);
        modeInfo.setText(cloud
            ? "Bulut modu: Kendi HTTPS sunucu adresini gir."
            : "Telefon modu: Termux'ta DeepSeek sunucusu çalışıyor olmalı.");
        localMode.setAlpha(cloud ? 0.55f : 1f);
        cloudMode.setAlpha(cloud ? 1f : 0.55f);
    }

    private void sendPrompt() {
        String text = prompt.getText().toString().trim();
        String url = (useCloud ? cloudUrl : localUrl).getText().toString().trim();
        String key = useCloud ? cloudKey.getText().toString().trim() : "";
        if (text.isEmpty()) {
            Toast.makeText(this, "Önce isteğini yaz.", Toast.LENGTH_SHORT).show();
            return;
        }
        if (url.isEmpty() || (useCloud && !url.startsWith("https://"))) {
            Toast.makeText(this, "Geçerli sunucu adresini gir. Bulut için HTTPS kullan.", Toast.LENGTH_LONG).show();
            return;
        }
        send.setEnabled(false);
        output.setText("DeepSeek yanıtı bekleniyor...");
        worker.execute(() -> {
            HttpURLConnection connection = null;
            try {
                JSONObject body = new JSONObject();
                body.put("model", "deepseek-coder");
                JSONArray messages = new JSONArray();
                messages.put(new JSONObject().put("role", "system").put("content",
                    "Türkçe konuş. Kullanıcının gereksinimlerini dikkatle takip et. Eksik kritik bilgi varsa kısa soru sor. Uygulama istenirse dosyaları ve kurulum adımlarını açıkça belirt. Bilmediğini uydurma."));
                messages.put(new JSONObject().put("role", "user").put("content", text));
                body.put("messages", messages);
                body.put("temperature", 0.2);
                body.put("max_tokens", 1200);
                connection = (HttpURLConnection) new URL(url).openConnection();
                connection.setRequestMethod("POST");
                connection.setConnectTimeout(20000);
                connection.setReadTimeout(180000);
                connection.setDoOutput(true);
                connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
                if (!key.isEmpty()) connection.setRequestProperty("Authorization", "Bearer " + key);
                try (OutputStream stream = connection.getOutputStream()) {
                    stream.write(body.toString().getBytes(StandardCharsets.UTF_8));
                }
                int code = connection.getResponseCode();
                java.io.InputStream stream = code >= 200 && code < 400
                    ? connection.getInputStream() : connection.getErrorStream();
                StringBuilder result = new StringBuilder();
                try (BufferedReader reader = new BufferedReader(new InputStreamReader(stream, StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = reader.readLine()) != null) result.append(line);
                }
                JSONObject response = new JSONObject(result.toString());
                if (code < 200 || code >= 300) throw new Exception("HTTP " + code + ": " + result);
                String answer = response.getJSONArray("choices").getJSONObject(0)
                    .getJSONObject("message").getString("content");
                runOnUiThread(() -> output.setText(answer));
            } catch (Exception ex) {
                runOnUiThread(() -> output.setText("Bağlantı hatası: " + ex.getMessage()
                    + "\n\nTelefon modunda Termux sunucusunu; bulut modunda HTTPS adresini ve anahtarı kontrol et."));
            } finally {
                if (connection != null) connection.disconnect();
                runOnUiThread(() -> send.setEnabled(true));
            }
        });
    }

    @Override protected void onDestroy() {
        worker.shutdownNow();
        super.onDestroy();
    }
}
