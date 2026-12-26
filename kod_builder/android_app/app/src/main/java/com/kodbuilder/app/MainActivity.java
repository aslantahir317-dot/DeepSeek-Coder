package com.kodbuilder.app;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.view.ViewGroup;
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
    private EditText endpoint, model, prompt;
    private TextView output;
    private Button send;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(12, 15, 30));
        getWindow().setNavigationBarColor(Color.rgb(12, 15, 30));
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(20, 24, 20, 16);
        root.setBackgroundColor(Color.rgb(12, 15, 30));

        TextView title = new TextView(this);
        title.setText("KOD BUILDER");
        title.setTextColor(Color.WHITE);
        title.setTextSize(25);
        title.setPadding(0, 0, 0, 6);
        root.addView(title);

        TextView subtitle = new TextView(this);
        subtitle.setText("Ne yapmak istediğini anlat. KOD seni dinlesin.");
        subtitle.setTextColor(Color.LTGRAY);
        root.addView(subtitle);

        endpoint = field("Model adresi", "http://127.0.0.1:8081/v1/chat/completions");
        model = field("Model adı", "deepseek-coder");
        prompt = field("Uygulamanı anlat...", "");
        prompt.setMinLines(4);
        prompt.setGravity(48);
        root.addView(endpoint);
        root.addView(model);
        root.addView(prompt);

        send = new Button(this);
        send.setText("KOD'A GÖNDER");
        root.addView(send);
        output = new TextView(this);
        output.setTextColor(Color.WHITE);
        output.setTextSize(15);
        output.setPadding(0, 18, 0, 12);
        ScrollView scroll = new ScrollView(this);
        scroll.addView(output);
        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
        setContentView(root);
        send.setOnClickListener(v -> sendPrompt());
    }

    private EditText field(String hint, String value) {
        EditText e = new EditText(this);
        e.setSingleLine(true);
        e.setHint(hint);
        e.setText(value);
        e.setTextColor(Color.WHITE);
        e.setHintTextColor(Color.GRAY);
        e.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(90, 110, 160)));
        return e;
    }

    private void sendPrompt() {
        String text = prompt.getText().toString().trim();
        String url = endpoint.getText().toString().trim();
        String modelName = model.getText().toString().trim();
        if (text.isEmpty()) {
            Toast.makeText(this, "Önce ne yapmak istediğini yaz.", Toast.LENGTH_SHORT).show();
            return;
        }
        send.setEnabled(false);
        output.setText("KOD isteğini değerlendiriyor...");
        worker.execute(() -> {
            HttpURLConnection connection = null;
            try {
                JSONObject body = new JSONObject();
                body.put("model", modelName);
                JSONArray messages = new JSONArray();
                messages.put(new JSONObject().put("role", "system").put("content",
                    "Türkçe konuş. Kullanıcının tüm gereksinimlerini dikkatle takip et. Eksik kritik bilgi varsa kısa soru sor. Bilmediğini uydurma."));
                messages.put(new JSONObject().put("role", "user").put("content", text));
                body.put("messages", messages);
                body.put("temperature", 0.2);
                connection = (HttpURLConnection) new URL(url).openConnection();
                connection.setRequestMethod("POST");
                connection.setConnectTimeout(15000);
                connection.setReadTimeout(120000);
                connection.setDoOutput(true);
                connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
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
                String answer = response.getJSONArray("choices").getJSONObject(0)
                    .getJSONObject("message").getString("content");
                runOnUiThread(() -> output.setText(answer));
            } catch (Exception ex) {
                runOnUiThread(() -> output.setText("Bağlantı hatası: " + ex.getMessage()
                    + "\n\nModel sunucusunun çalıştığını ve adresin doğru olduğunu kontrol et."));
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
