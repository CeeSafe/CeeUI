// SPDX-License-Identifier: MIT
// The service that keeps an app's process going while it shares where the device is in the background (CeeSafe ADR
// 0463, LocateFor.Sharing), in an APK that ceeui-pack builds with --location-background. Android wants such a service in
// the APK itself and shows its notification meanwhile. It measures nothing: CeeSafe's runtime (Locate.java, which
// another class loader has) starts it with the notification's words, reads the positions and stops it. The two tell each
// other how it is in the system property "ceesafe.location", on the main thread both.
package org.ceesafe;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.os.Build;
import android.os.IBinder;

public final class LocationService extends Service {
    private static final String CHANNEL = "ceesafe-location";
    private static final int NOTIFICATION = 463;
    private static final String TITLE = "ceesafe.location.title";
    private static final String TEXT = "ceesafe.location.text";
    private static final String STOP = "ceesafe.location.stop";
    private static final String PRESSED = "ceesafe.location.pressed";
    /** "starting" and "ending" come from the runtime; "on", "stopped" (the Stop button) and "gone" go to it. */
    private static final String STATE = "ceesafe.location";

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent == null) {
            stopSelf();
            return START_NOT_STICKY;
        }
        if (intent.hasExtra(PRESSED)) {
            System.setProperty(STATE, "stopped");
            stopSelf();
            return START_NOT_STICKY;
        }
        boolean shown = false;
        try {
            // Even when it is to end at once: a service started for the foreground must show its notification, or the
            // system ends the app.
            Notification notification = notification(intent);
            if (Build.VERSION.SDK_INT >= 29) {
                startForeground(NOTIFICATION, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION);
            } else {
                startForeground(NOTIFICATION, notification);
            }
            shown = true;
        } catch (IllegalStateException | SecurityException refused) {
            // The app went to the background meanwhile, or its permission was taken away.
        }
        if (shown && !"ending".equals(System.getProperty(STATE))) {
            System.setProperty(STATE, "on");
        } else {
            System.setProperty(STATE, "gone");
            stopSelf(startId);
        }
        // Started again by the system, it would have no program to keep going.
        return START_NOT_STICKY;
    }

    private Notification notification(Intent intent) {
        String title = intent.getStringExtra(TITLE);
        Notification.Builder builder;
        if (Build.VERSION.SDK_INT >= 26) {
            // Named by its title, the app's own words in its user's language; without a sound.
            NotificationChannel channel = new NotificationChannel(CHANNEL,
                    title != null && !title.isEmpty() ? title : getApplicationInfo().loadLabel(getPackageManager()),
                    NotificationManager.IMPORTANCE_LOW);
            channel.setShowBadge(false);
            getSystemService(NotificationManager.class).createNotificationChannel(channel);
            builder = new Notification.Builder(this, CHANNEL);
        } else {
            builder = new Notification.Builder(this);
        }
        int icon = getApplicationInfo().icon;
        builder.setSmallIcon(icon != 0 ? icon : android.R.drawable.ic_menu_mylocation) // an APK may have no icon
                .setContentTitle(title)
                .setContentText(intent.getStringExtra(TEXT))
                .setOngoing(true)
                .setShowWhen(false);
        Intent open = getPackageManager().getLaunchIntentForPackage(getPackageName());
        if (open != null) {
            builder.setContentIntent(PendingIntent.getActivity(this, NOTIFICATION, open, PendingIntent.FLAG_IMMUTABLE));
        }
        String stop = intent.getStringExtra(STOP);
        if (stop != null && !stop.isEmpty()) {
            PendingIntent pressed = PendingIntent.getService(this, NOTIFICATION,
                    new Intent(this, LocationService.class).putExtra(PRESSED, true), PendingIntent.FLAG_IMMUTABLE);
            builder.addAction(new Notification.Action.Builder(null, stop, pressed).build());
        }
        if (Build.VERSION.SDK_INT >= 31) {
            builder.setForegroundServiceBehavior(Notification.FOREGROUND_SERVICE_IMMEDIATE);
        }
        return builder.build();
    }

    /** The app was swiped away: its program ends, and the sharing with it. */
    @Override
    public void onTaskRemoved(Intent root) {
        stopSelf();
    }

    @Override
    public void onDestroy() {
        if ("on".equals(System.getProperty(STATE))) { // else it was stopped, or another sharing is starting
            System.setProperty(STATE, "gone");
        }
        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}
