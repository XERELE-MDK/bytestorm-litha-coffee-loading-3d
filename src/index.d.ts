import { CoffeeLoader, CoffeeLoaderOptions } from 'litha-coffee-loading'

export interface CoffeeLoader3DOptions extends CoffeeLoaderOptions {
  /** URL of the glTF model. Default: the litha-machine.glb shipped with the package (resolved next to the module). */
  modelUrl?: string | URL
  /** false keeps the 2D SVG loader. Default true. */
  render3d?: boolean
}

/** Same API as CoffeeLoader, drawn in real-time 3D (WebGL), with an automatic 2D fallback. */
export declare class CoffeeLoader3D extends CoffeeLoader {
  constructor(options?: CoffeeLoader3DOptions)
  /** true while the 3D scene is in use; false when it fell back to 2D. */
  readonly is3D: boolean
  static wrap<T>(task: Promise<T> | ((loader: CoffeeLoader3D) => Promise<T>), options?: CoffeeLoader3DOptions): Promise<T>
}

export declare function webglSupported(): boolean
export { CoffeeLoader } from 'litha-coffee-loading'
export default CoffeeLoader3D
