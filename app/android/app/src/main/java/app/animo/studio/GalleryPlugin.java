package app.animo.studio;

import android.content.ContentResolver;
import android.content.ContentValues;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.io.OutputStream;

/**
 * Salva um vídeo ou GIF exportado na galeria do tablet (MediaStore), na pasta
 * "Animô" de Filmes (vídeo) ou Imagens (GIF). Do Android 10 em diante não
 * precisa de permissão nenhuma; antes disso o app usa o Compartilhar.
 */
@CapacitorPlugin(name = "Gallery")
public class GalleryPlugin extends Plugin {

    @PluginMethod
    public void save(PluginCall call) {
        String path = call.getString("path");
        String name = call.getString("name", "animacao");
        String mime = call.getString("mime", "video/mp4");
        if (path == null) {
            call.reject("Sem arquivo.");
            return;
        }
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) {
            call.reject("Android antigo: use Compartilhar.", "UNSUPPORTED");
            return;
        }
        boolean video = mime.startsWith("video/");
        File src = new File(Uri.parse(path).getPath());
        ContentResolver resolver = getContext().getContentResolver();
        Uri collection = video
            ? MediaStore.Video.Media.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY)
            : MediaStore.Images.Media.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY);
        ContentValues values = new ContentValues();
        values.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
        values.put(MediaStore.MediaColumns.MIME_TYPE, mime);
        values.put(MediaStore.MediaColumns.RELATIVE_PATH, (video ? Environment.DIRECTORY_MOVIES : Environment.DIRECTORY_PICTURES) + "/Animô");
        values.put(MediaStore.MediaColumns.IS_PENDING, 1);
        Uri item = null;
        try {
            item = resolver.insert(collection, values);
            if (item == null) throw new Exception("MediaStore recusou o arquivo.");
            try (InputStream in = new FileInputStream(src); OutputStream out = resolver.openOutputStream(item)) {
                if (out == null) throw new Exception("Não abriu a galeria para escrever.");
                byte[] buf = new byte[64 * 1024];
                int n;
                while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            }
            ContentValues done = new ContentValues();
            done.put(MediaStore.MediaColumns.IS_PENDING, 0);
            resolver.update(item, done, null, null);
            JSObject ret = new JSObject();
            ret.put("uri", item.toString());
            call.resolve(ret);
        } catch (Exception e) {
            if (item != null) resolver.delete(item, null, null);
            call.reject(e.getMessage() != null ? e.getMessage() : "Não deu para salvar.");
        }
    }
}
