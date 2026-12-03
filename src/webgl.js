// Kept apart from scene3d.js so checking for WebGL never pulls three.js into the bundle.
export function webglSupported() {
  try {
    if (typeof document === 'undefined' || typeof window === 'undefined') return false
    const c = document.createElement('canvas')
    return !!(window.WebGL2RenderingContext && c.getContext('webgl2'))
  } catch {
    return false
  }
}
