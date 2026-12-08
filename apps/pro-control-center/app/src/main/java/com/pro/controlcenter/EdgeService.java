package com.pro.controlcenter;

import android.app.Service;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.IBinder;
import android.provider.Settings;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;

public class EdgeService extends Service {
    private WindowManager wm;
    private View handle, panel;
    private float downX;
    private int dp(float v) { return (int)(v * getResources().getDisplayMetrics().density + 0.5f); }

    @Override public void onCreate() {
        super.onCreate();
        wm = (WindowManager)getSystemService(WINDOW_SERVICE);
        showHandle();
    }

    private int overlayType() {
        return Build.VERSION.SDK_INT >= 26 ? WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
                : WindowManager.LayoutParams.TYPE_PHONE;
    }

    private GradientDrawable shape(int color, int radius) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color); d.setCornerRadius(dp(radius));
        return d;
    }

    private TextView label(String text, int size) {
        TextView t = new TextView(this);
        t.setText(text); t.setTextColor(Color.WHITE); t.setTextSize(size);
        t.setGravity(Gravity.CENTER); t.setPadding(dp(8), dp(10), dp(8), dp(10));
        return t;
    }

    private void showHandle() {
        if (handle != null) return;
        TextView h = label("‹", 27);
        h.setBackground(shape(Color.rgb(35, 125, 230), 18));
        handle = h;
        WindowManager.LayoutParams p = new WindowManager.LayoutParams(dp(24), dp(104), overlayType(),
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
                PixelFormat.TRANSLUCENT);
        p.gravity = Gravity.RIGHT | Gravity.CENTER_VERTICAL;
        h.setOnTouchListener((v, e) -> {
            if (e.getAction() == MotionEvent.ACTION_DOWN) { downX = e.getRawX(); return true; }
            if (e.getAction() == MotionEvent.ACTION_UP) {
                if (downX - e.getRawX() > dp(25)) showPanel();
                return true;
            }
            return true;
        });
        wm.addView(handle, p);
    }

    private void addButton(LinearLayout parent, String title, Runnable action) {
        TextView b = label(title, 15);
        b.setBackground(shape(Color.rgb(38, 55, 78), 16));
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, dp(72), 1);
        p.setMargins(dp(4), dp(5), dp(4), dp(5));
        parent.addView(b, p);
        b.setOnClickListener(v -> action.run());
    }

    private void settings(String action) {
        try { startActivity(new Intent(action).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
        catch (Exception ignored) { }
    }

    private void showPanel() {
        if (panel != null) return;
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(16), dp(18), dp(16), dp(18));
        root.setBackground(shape(Color.rgb(13, 20, 32), 26));

        TextView head = label("PRO  •  Control Center", 20);
        head.setTextColor(Color.rgb(75, 165, 255));
        root.addView(head);

        LinearLayout r1 = new LinearLayout(this);
        addButton(r1, "Wi-Fi", () -> settings("android.settings.panel.internet_connectivity"));
        addButton(r1, "Bluetooth", () -> settings("android.settings.BLUETOOTH_SETTINGS"));
        root.addView(r1);

        LinearLayout r2 = new LinearLayout(this);
        addButton(r2, "الإنترنت", () -> settings("android.settings.panel.internet_connectivity"));
        addButton(r2, "وضع الطيران", () -> settings("android.settings.AIRPLANE_MODE_SETTINGS"));
        root.addView(r2);

        LinearLayout r3 = new LinearLayout(this);
        addButton(r3, "الصوت", () -> settings("android.settings.SOUND_SETTINGS"));
        addButton(r3, "الإعدادات", () -> settings("android.settings.SETTINGS"));
        root.addView(r3);

        root.addView(label("السطوع", 14));
        SeekBar brightness = new SeekBar(this);
        brightness.setMax(255);
        try { brightness.setProgress(Settings.System.getInt(getContentResolver(), Settings.System.SCREEN_BRIGHTNESS)); }
        catch (Exception ignored) { }
        brightness.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            public void onProgressChanged(SeekBar s, int value, boolean user) {
                if (user && Settings.System.canWrite(EdgeService.this))
                    Settings.System.putInt(getContentResolver(), Settings.System.SCREEN_BRIGHTNESS, value);
            }
            public void onStartTrackingTouch(SeekBar s) { }
            public void onStopTrackingTouch(SeekBar s) { }
        });
        root.addView(brightness);

        TextView close = label("إغلاق", 15);
        close.setBackground(shape(Color.rgb(35, 125, 230), 16));
        close.setOnClickListener(v -> closePanel());
        root.addView(close);

        panel = root;
        WindowManager.LayoutParams p = new WindowManager.LayoutParams(dp(310), WindowManager.LayoutParams.WRAP_CONTENT,
                overlayType(), WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE |
                WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN, PixelFormat.TRANSLUCENT);
        p.gravity = Gravity.RIGHT | Gravity.CENTER_VERTICAL;
        p.x = dp(8);
        wm.addView(panel, p);
    }

    private void closePanel() {
        if (panel != null) { try { wm.removeView(panel); } catch (Exception ignored) { } panel = null; }
    }

    @Override public int onStartCommand(Intent i, int flags, int id) { return START_STICKY; }
    @Override public void onDestroy() {
        closePanel();
        if (handle != null) { try { wm.removeView(handle); } catch (Exception ignored) { } handle = null; }
        super.onDestroy();
    }
    @Override public IBinder onBind(Intent i) { return null; }
}
