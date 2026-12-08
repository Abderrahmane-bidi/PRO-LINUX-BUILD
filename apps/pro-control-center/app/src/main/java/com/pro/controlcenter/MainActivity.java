package com.pro.controlcenter;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.provider.Settings;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.graphics.Color;

public class MainActivity extends Activity {
    private int dp(float v) { return (int)(v * getResources().getDisplayMetrics().density + 0.5f); }

    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(24), dp(36), dp(24), dp(24));
        page.setBackgroundColor(Color.rgb(12, 18, 30));

        TextView title = new TextView(this);
        title.setText("PRO CONTROL CENTER");
        title.setTextColor(Color.rgb(70, 160, 255));
        title.setTextSize(25);
        title.setGravity(Gravity.CENTER);
        title.setPadding(0, dp(10), 0, dp(18));
        page.addView(title);

        TextView info = new TextView(this);
        info.setText("مركز تحكم بتصميم PRO مستوحى من Realme UI\\n\\nفعّل إذن الظهور فوق التطبيقات، ثم اضغط تشغيل. اسحب من الحافة اليمنى نحو اليسار لفتح اللوحة.");
        info.setTextColor(Color.WHITE);
        info.setTextSize(16);
        info.setPadding(0, dp(12), 0, dp(24));
        page.addView(info);

        Button overlay = new Button(this);
        overlay.setText("منح إذن الظهور فوق التطبيقات");
        overlay.setOnClickListener(v -> startActivity(new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                Uri.parse("package:" + getPackageName()))));
        page.addView(overlay);

        Button write = new Button(this);
        write.setText("السماح بتعديل السطوع");
        write.setOnClickListener(v -> startActivity(new Intent(Settings.ACTION_MANAGE_WRITE_SETTINGS,
                Uri.parse("package:" + getPackageName()))));
        page.addView(write);

        Button start = new Button(this);
        start.setText("تشغيل PRO Control Center");
        start.setOnClickListener(v -> {
            if (!Settings.canDrawOverlays(this)) {
                startActivity(new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                        Uri.parse("package:" + getPackageName())));
            } else {
                startService(new Intent(this, EdgeService.class));
                info.setText("مركز PRO يعمل. اسحب المقبض الأزرق من الحافة اليمنى نحو اليسار. لإيقافه اضغط إيقاف.");
            }
        });
        page.addView(start);

        Button stop = new Button(this);
        stop.setText("إيقاف مركز التحكم");
        stop.setOnClickListener(v -> stopService(new Intent(this, EdgeService.class)));
        page.addView(stop);

        setContentView(page);
    }
}
