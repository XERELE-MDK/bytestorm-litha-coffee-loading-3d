import { CoffeeLoader, CoffeeLoaderOptions } from 'litha-coffee-loading'

export interface CoffeeLoader3DOptions extends CoffeeLoaderOptions {
  /**
   * Folder holding machines/<machine>.glb and cups/<cup>.glb. Default: the package's own assets/ folder.
   * Set it when your bundler or CDN serves the models elsewhere.
   */
  assetsUrl?: string | URL
  /** false keeps the 2D SVG loader. Default true. */
  render3d?: boolean
}

/** Same API as CoffeeLoader, drawn in real-time 3D (WebGL), with an automatic 2D fallback. */
export declare class CoffeeLoader3D extends CoffeeLoader {
  constructor(options?: CoffeeLoader3DOptions)
  /** true while the 3D scene is in use; false when it fell back to 2D. */
  readonly is3D: boolean
  static wrap<T>(task: Promise<T> | ((loader: CoffeeLoader3D) => Promise<T>), options?: CoffeeLoader3DOptions): Promise<T>
  /** Downloads three.js and the models ahead of time so the first loader opens straight in 3D. Resolves to false when 3D is not possible. */
  static preload(options?: { machine?: 'modern' | 'silver'; cup?: 'glass' | 'ribbed' | 'mug' | 'cup' | 'latte'; assetsUrl?: string | URL }): Promise<boolean>
  /** One shared 3D loader for every fetch() slower than `delay` ms (default 400). Returns a function that stops watching. */
  static watchFetch(
    options?: CoffeeLoader3DOptions & { delay?: number; filter?: (url: string, init?: RequestInit) => boolean },
  ): () => void
}

export declare function webglSupported(): boolean
/** Registers <litha-coffee-loading-3d> (or your own tag name) for React, Vue, Angular, Svelte or plain HTML. */
export declare function defineCoffeeLoader3DElement(tagName?: string): CustomElementConstructor | undefined
export declare const MACHINES_3D: Array<'modern' | 'silver'>
export declare const CUPS_3D: Array<'glass' | 'ribbed' | 'mug' | 'cup' | 'latte'>
export { CoffeeLoader } from 'litha-coffee-loading'
export default CoffeeLoader3D
