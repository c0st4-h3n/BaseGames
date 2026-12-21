package app.animo.studio;

import android.view.Window;
import android.view.WindowManager;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/**
 * Tela cheia do editor (modo imersivo do Android).
 *
 * Esconde a barra de status e a de navegação. Um deslize na borda mostra as
 * barras por alguns segundos, e elas somem sozinhas de novo, para não
 * atrapalhar o traço. Com a tela cheia ligada, a tela também não apaga.
 */
@CapacitorPlugin(name = "Immersive")
public class ImmersivePlugin extends Plugin {

    private boolean on = false;

    @PluginMethod
    public void set(PluginCall call) {
        boolean want = Boolean.TRUE.equals(call.getBoolean("on", false));
        getActivity().runOnUiThread(() -> {
            apply(want);
            JSObject ret = new JSObject();
            ret.put("on", on);
            call.resolve(ret);
        });
    }

    @Override
    protected void handleOnResume() {
        super.handleOnResume();
        // Voltando de outro app, o Android mostra as barras de novo.
        if (on) getActivity().runOnUiThread(() -> apply(true));
    }

    private void apply(boolean want) {
        Window window = getActivity().getWindow();
        WindowInsetsControllerCompat controller = WindowCompat.getInsetsController(window, window.getDecorView());
        if (want) {
            controller.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
            controller.hide(WindowInsetsCompat.Type.systemBars());
            window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        } else {
            controller.show(WindowInsetsCompat.Type.systemBars());
            window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        }
        on = want;
    }
}
