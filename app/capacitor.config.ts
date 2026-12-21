import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'app.animo.studio',
  appName: 'Animô',
  webDir: 'dist',
  android: {
    // A folha precisa receber a caneta sem atraso: nada de zoom do WebView.
    allowMixedContent: false,
    captureInput: true,
  },
  plugins: {
    // As barras do Android ficam por cima do app e o CSS usa env(safe-area-inset-*).
    SystemBars: { insetsHandling: 'native', initialViewportFitValueHint: 'cover' },
  },
};

export default config;
