# Changelog

## 1.1.0

### Changed
- Package restructured into small modules: `palettes` (all colour data), `formats`, `styles`, `theme`, `fonts`, `figure`, `colors.named`, `colors.categorical` and `colors.colormaps`. Old import paths (`stylia.config`, `stylia.vars`, `stylia.colors.colors`) still work.
- scikit-learn is no longer a dependency; the quantile transform used by colormaps is now implemented with NumPy. It uses the linear percentile method of scikit-learn 1.9 and earlier; scikit-learn 1.10 changed its method, which shifted colours very slightly. Dependencies are `matplotlib>=3.7` and `numpy>=1.22`.
- Python 3.9 or later is required.
- Grid, tick and spine settings now live in `rcParams`, so plain Matplotlib axes get the same look.
- `font.sans-serif` falls back to Liberation Sans, Helvetica and DejaVu Sans when Arial is unavailable.

### Fixed
- Importing stylia no longer deletes Matplotlib's font cache or changes `LC_CTYPE`.
- Accessing an axis (`axs[0]`) no longer resets its labels to "X-axis / Units"; new axes have no placeholder labels.
- `AxisManager` works for 1×N and N×1 grids, and `axs[i, j]` followed by `axs.next()` now continues from the right panel.
- `save_figure` honours `pad`, accepts `fig=`, `dpi=` and any `savefig` keyword, and saves the intended figure.
- `FadingColormap()` without arguments consistently uses `crimson`.
- Error bars drawn by `ax.bar` and `ax.barh` now use the style's foreground colour (plum in the `ersilia` style) instead of Matplotlib's fixed black. Pass `ecolor=` to override.

### Added
- `stylia.context(format=..., style=...)`, `stylia.reset()` and `stylia.use()`.
- `register_format`, `register_style`, `register_named_palette`, `CategoricalPalette.register`, and the `Format` and `Style` dataclasses.
- Matplotlib style sheets: `plt.style.use(["stylia.mplstyle.print", "stylia.mplstyle.article"])`.
- Colormap presets registered with Matplotlib as `stylia.<name>`.
- `stylia.rc_params()`, `stylia.stylize(ax)`, `fit_transform` on colormaps, `CategoricalPalette.as_cmap()`, `stylia.__version__`, `py.typed`.
- Test suite and CI (ruff plus pytest on Linux, macOS and Windows, Python 3.9–3.13).

### Deprecated
- `ContinuousColormap`, `ContinuousColorMap`, `Palette`, `CategoricalColorMap` and `NamedColorMaps` now raise a `DeprecationWarning`.
