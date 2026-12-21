declare const __APP_VERSION__: string;
declare const __APP_BUILD__: string;
declare const __APP_COMMIT__: string;

export const APP_VERSION = __APP_VERSION__;
export const APP_BUILD = __APP_BUILD__;
export const APP_COMMIT = __APP_COMMIT__;

/** "0.1.0 · build 12" (ou "build local" fora do GitHub). */
export const versionLabel = `${APP_VERSION} · build ${APP_BUILD}`;
