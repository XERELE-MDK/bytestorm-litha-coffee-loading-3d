// Kept apart from scene3d.js so checking for WebGL never pulls three.js into the bundle.
let supported

/** true when the browser can draw the 3D scene (WebGL 2). Checked once, then remembered. */
export function webglSupported() {
  if (supported !== undefined) return supported
  try {
    if (typeof document === 'undefined' || typeof window === 'undefined' || !window.WebGL2RenderingContext) return (supported = false)
    const gl = document.createElement('canvas').getContext('webgl2')
    supported = !!gl
    // Release the test context at once: browsers allow only a few live WebGL contexts per page.
    gl?.getExtension('WEBGL_lose_context')?.loseContext()
  } catch {
    supported = false
  }
  return supported
}
