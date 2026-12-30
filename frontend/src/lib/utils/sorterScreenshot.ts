const MAX_CARD_CAPTURE_WIDTH = 1208; // 1152px (max-w-6xl) + 28px * 2 padding
const MAX_LIST_CAPTURE_WIDTH = 824; // 768px (max-w-3xl) + 28px * 2 padding
const MIN_CAPTURE_WIDTH = 320;

const externalStylesheetCache = new Map<string, Promise<string | null>>();

export type ScreenshotTheme = 'light' | 'dark';
export type SorterLayoutMode = 'card' | 'list';

function fetchExternalStylesheet(href: string): Promise<string | null> {
	const cached = externalStylesheetCache.get(href);
	if (cached) return cached;

	const req = fetch(href, { mode: 'cors' })
		.then(async (res) => {
			if (!res.ok) return null;
			return res.text();
		})
		.catch(() => null);

	externalStylesheetCache.set(href, req);
	return req;
}

function blobToDataUrl(blob: Blob): Promise<string> {
	return new Promise((resolve, reject) => {
		const reader = new FileReader();
		reader.onloadend = () => {
			if (typeof reader.result === 'string') {
				resolve(reader.result);
			} else {
				reject(new Error('Failed to read image blob'));
			}
		};
		reader.onerror = () => reject(reader.error ?? new Error('FileReader error'));
		reader.readAsDataURL(blob);
	});
}

async function waitForImages(root: HTMLElement, timeoutMs = 6000): Promise<void> {
	const imgs = Array.from(root.querySelectorAll('img'));
	const pending: Promise<void>[] = [];

	for (const img of imgs) {
		if (img.loading === 'lazy') {
			img.loading = 'eager';
		}
		if (img.complete && img.naturalWidth > 0) continue;
		if (!img.getAttribute('src')) continue;

		pending.push(
			new Promise<void>((resolve) => {
				const done = () => {
					img.removeEventListener('load', done);
					img.removeEventListener('error', done);
					resolve();
				};
				img.addEventListener('load', done, { once: true });
				img.addEventListener('error', done, { once: true });
			})
		);
	}

	if (pending.length === 0) return;

	await Promise.race([
		Promise.all(pending),
		new Promise<void>((resolve) => setTimeout(resolve, timeoutMs))
	]);
}

function nextFrame(win: Window): Promise<void> {
	return new Promise((resolve) => win.requestAnimationFrame(() => resolve()));
}

function getResponsiveCaptureWidth(layoutMode: SorterLayoutMode): number {
	const viewportWidth = Math.round(
		window.innerWidth || document.documentElement.clientWidth || 390
	);
	const maxWidth = layoutMode === 'list' ? MAX_LIST_CAPTURE_WIDTH : MAX_CARD_CAPTURE_WIDTH;
	return Math.max(MIN_CAPTURE_WIDTH, Math.min(viewportWidth, maxWidth));
}

async function mountResponsiveCloneInIframe(
	sourceEl: HTMLElement,
	theme: ScreenshotTheme,
	captureWidth: number
): Promise<{ clone: HTMLElement; height: number; cleanup: () => void }> {
	const iframe = document.createElement('iframe');
	iframe.setAttribute('aria-hidden', 'true');
	iframe.tabIndex = -1;
	iframe.style.position = 'fixed';
	iframe.style.top = '0';
	iframe.style.left = '-10000px';
	iframe.style.width = `${captureWidth}px`;
	iframe.style.height = '1200px';
	iframe.style.border = '0';
	iframe.style.pointerEvents = 'none';
	iframe.style.zIndex = '-1';

	document.body.appendChild(iframe);

	const cleanup = () => {
		if (iframe.parentNode) {
			iframe.parentNode.removeChild(iframe);
		}
	};

	try {
		const iframeDoc = iframe.contentDocument;
		const iframeWin = iframe.contentWindow;
		if (!iframeDoc || !iframeWin) {
			throw new Error('Could not access offscreen capture iframe');
		}

		iframeDoc.open();
		iframeDoc.write(
			'<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"></head><body></body></html>'
		);
		iframeDoc.close();

		iframeDoc.documentElement.className = document.documentElement.className;
		if (document.documentElement.getAttribute('style')) {
			iframeDoc.documentElement.setAttribute(
				'style',
				document.documentElement.getAttribute('style') || ''
			);
		}
		if (theme === 'dark') {
			iframeDoc.documentElement.classList.add('dark');
			iframeDoc.documentElement.style.colorScheme = 'dark';
		} else {
			iframeDoc.documentElement.classList.remove('dark');
			iframeDoc.documentElement.style.colorScheme = 'light';
		}

		const base = iframeDoc.createElement('base');
		base.href = `${window.location.origin}/`;
		iframeDoc.head.appendChild(base);

		const styleLoadPromises: Promise<void>[] = [];
		const headNodes = document.head.querySelectorAll('link[rel="stylesheet"], style');
		for (const node of headNodes) {
			if (node.tagName === 'LINK') {
				const linkEl = node as HTMLLinkElement;
				const href = linkEl.href;
				let isExternal = false;
				try {
					isExternal =
						Boolean(href) &&
						new URL(href, window.location.origin).origin !== window.location.origin;
				} catch {
					isExternal = false;
				}

				if (isExternal && href) {
					styleLoadPromises.push(
						fetchExternalStylesheet(href).then((cssText) => {
							if (cssText) {
								const styleEl = iframeDoc.createElement('style');
								styleEl.textContent = cssText;
								iframeDoc.head.appendChild(styleEl);
							} else {
								const imported = iframeDoc.importNode(node, true) as HTMLLinkElement;
								imported.crossOrigin = 'anonymous';
								iframeDoc.head.appendChild(imported);
							}
						})
					);
					continue;
				}

				const imported = iframeDoc.importNode(node, true);
				styleLoadPromises.push(
					new Promise<void>((resolve) => {
						const done = () => resolve();
						imported.addEventListener('load', done, { once: true });
						imported.addEventListener('error', done, { once: true });
					})
				);
				iframeDoc.head.appendChild(imported);
			} else {
				const imported = iframeDoc.importNode(node, true);
				iframeDoc.head.appendChild(imported);
			}
		}

		if (styleLoadPromises.length > 0) {
			await Promise.race([
				Promise.all(styleLoadPromises),
				new Promise<void>((resolve) => setTimeout(resolve, 4000))
			]);
		}

		// Freeze animations/transitions and hide moving card sheen overlay so it doesn't freeze over faces
		const freezeStyle = iframeDoc.createElement('style');
		freezeStyle.textContent = `
			html, body {
				-webkit-text-size-adjust: 100% !important;
				text-size-adjust: 100% !important;
			}
			*, *::before, *::after {
				animation: none !important;
				transition: none !important;
			}
			.shiny-card::after {
				display: none !important;
			}
		`;
		iframeDoc.head.appendChild(freezeStyle);

		const isCompact = captureWidth < 640;
		const bodyFontFamily = window.getComputedStyle(document.body).fontFamily;

		iframeDoc.body.style.margin = '0';
		iframeDoc.body.style.padding = '0';
		iframeDoc.body.style.width = `${captureWidth}px`;
		iframeDoc.body.style.overflow = 'hidden';
		if (bodyFontFamily) {
			iframeDoc.body.style.fontFamily = bodyFontFamily;
		}

		// Build a styled capture frame matching SorterLayout's exact surface + AppBackground
		const wrapper = iframeDoc.createElement('div');
		wrapper.className = 'relative overflow-hidden bg-red-50/30 dark:bg-zinc-950';
		wrapper.style.position = 'relative';
		wrapper.style.width = `${captureWidth}px`;
		wrapper.style.minWidth = `${captureWidth}px`;
		wrapper.style.boxSizing = 'border-box';
		wrapper.style.overflow = 'hidden';
		if (bodyFontFamily) {
			wrapper.style.fontFamily = bodyFontFamily;
		}

		// Clone AppBackground (dotted grid, soft glows, and floating team icons) from SorterLayout
		const layoutRoot = sourceEl.closest<HTMLElement>('[data-sorter-layout="true"]');
		const sourceBg =
			layoutRoot?.querySelector<HTMLElement>(':scope > .fixed.inset-0') ??
			document.querySelector<HTMLElement>('[data-sorter-layout="true"] > .fixed.inset-0');

		if (sourceBg) {
			const bgClone = iframeDoc.importNode(sourceBg, true) as HTMLElement;
			bgClone.style.position = 'absolute';
			bgClone.style.top = '0';
			bgClone.style.right = '0';
			bgClone.style.bottom = '0';
			bgClone.style.left = '0';
			bgClone.style.width = '100%';
			bgClone.style.height = '100%';
			bgClone.style.zIndex = '0';

			// Show floating decor icons in both mobile and wide screenshots
			const hiddenDecors = bgClone.querySelectorAll<HTMLElement>('.hidden');
			for (const el of hiddenDecors) {
				el.classList.remove('hidden');
				el.style.display = 'block';
			}

			wrapper.appendChild(bgClone);
		}

		const clone = iframeDoc.importNode(sourceEl, true) as HTMLElement;
		clone.setAttribute('data-screenshot-content', 'true');
		clone.style.position = 'relative';
		clone.style.zIndex = '10';
		clone.style.width = '100%';
		clone.style.maxWidth = 'none';
		clone.style.margin = '0';
		clone.style.paddingTop = isCompact ? '20px' : '28px';
		clone.style.paddingRight = isCompact ? '16px' : '28px';
		clone.style.paddingBottom = isCompact ? '20px' : '28px';
		clone.style.paddingLeft = isCompact ? '16px' : '28px';
		clone.style.boxSizing = 'border-box';
		clone.style.opacity = '1';

		// Ensure Tailwind v4 mx-auto (margin-inline: auto) centers reliably in iframe + foreignObject
		const centeredEls = clone.querySelectorAll<HTMLElement>('.mx-auto');
		for (const el of centeredEls) {
			el.style.marginLeft = 'auto';
			el.style.marginRight = 'auto';
		}

		// Remove ignored blocks (edit pencils, warning banners, empty placeholder descriptions, etc.)
		const ignored = clone.querySelectorAll('[data-screenshot-ignore="true"]');
		for (const el of ignored) {
			el.remove();
		}

		// Flatten 3D flip cards in the screenshot clone so SVG foreignObject renders
		// both revealed and manually closed cards crisply without 3D mirroring artifacts.
		const hiddenFaces = clone.querySelectorAll<HTMLElement>('[data-card-visible="false"]');
		for (const el of hiddenFaces) {
			el.remove();
		}
		const flipInners = clone.querySelectorAll<HTMLElement>('.flip-card-inner');
		for (const el of flipInners) {
			el.style.transform = 'none';
			el.style.transformStyle = 'flat';
		}
		const visibleFaces = clone.querySelectorAll<HTMLElement>('[data-card-visible="true"]');
		for (const el of visibleFaces) {
			el.style.transform = 'none';
			el.style.backfaceVisibility = 'visible';
		}

		const footerEl = clone.querySelector<HTMLElement>('[data-screenshot-footer="true"]');
		if (footerEl) {
			footerEl.style.marginTop = isCompact ? '20px' : '28px';
			footerEl.style.paddingBottom = '0';
			footerEl.style.opacity = '1';
		}

		// Clean up images and remove blurhash placeholder canvases
		const canvases = clone.querySelectorAll<HTMLCanvasElement>('canvas');
		for (const canvas of canvases) {
			canvas.remove();
		}

		const preCloneImgs = clone.querySelectorAll<HTMLImageElement>('img');
		for (const img of preCloneImgs) {
			img.classList.remove('blur-sm');
			img.style.filter = 'none';
			img.style.opacity = '1';
			if (img.hasAttribute('srcset')) {
				img.removeAttribute('srcset');
			}
		}

		wrapper.appendChild(clone);
		iframeDoc.body.appendChild(wrapper);
		void wrapper.offsetHeight;

		if (iframeDoc.fonts?.ready) {
			await iframeDoc.fonts.ready;
		}
		await waitForImages(wrapper);
		await nextFrame(iframeWin);
		await nextFrame(iframeWin);

		const measuredHeight = Math.ceil(
			Math.max(wrapper.scrollHeight, wrapper.getBoundingClientRect().height)
		);
		iframe.style.height = `${measuredHeight}px`;
		wrapper.style.height = `${measuredHeight}px`;
		await nextFrame(iframeWin);

		return { clone: wrapper, height: measuredHeight, cleanup };
	} catch (error) {
		cleanup();
		throw error;
	}
}

export function buildSorterScreenshotFilename(
	title: string,
	layoutMode: SorterLayoutMode,
	theme: ScreenshotTheme
): string {
	const slug = title
		.toLowerCase()
		.normalize('NFKD')
		.replace(/[\u0300-\u036f]/g, '')
		.replace(/[^a-z0-9]+/g, '-')
		.replace(/^-+|-+$/g, '')
		.slice(0, 40);
	const base = slug ? `mypage48-oshi-sorter-${slug}` : 'mypage48-oshi-sorter';
	return `${base}-${layoutMode}-${theme}.png`;
}

export async function captureSorterScreenshot(
	element: HTMLElement,
	filename: string,
	options: {
		theme?: ScreenshotTheme;
		layoutMode?: SorterLayoutMode;
	} = {}
): Promise<void> {
	const theme = options.theme ?? 'light';
	const layoutMode = options.layoutMode ?? 'card';
	const captureWidth = getResponsiveCaptureWidth(layoutMode);

	const { domToBlob } = await import('modern-screenshot');

	if (document.fonts?.ready) {
		await document.fonts.ready;
	}
	await waitForImages(element);

	const dataUrlCache = new Map<string, Promise<string | false>>();
	const origin = window.location.origin;

	const fetchFn = (url: string): Promise<string | false> => {
		if (!url || url.startsWith('data:') || url.startsWith('blob:')) {
			return Promise.resolve(false);
		}

		let parsed: URL;
		try {
			parsed = new URL(url, origin);
		} catch {
			return Promise.resolve(false);
		}

		const isExternal = parsed.origin !== origin;
		const targetUrl = isExternal ? `/proxy/image?url=${encodeURIComponent(parsed.href)}` : url;

		const cached = dataUrlCache.get(targetUrl);
		if (cached) return cached;

		const request = fetch(targetUrl)
			.then(async (res) => {
				if (!res.ok) return false;
				const blob = await res.blob();
				return blobToDataUrl(blob);
			})
			.catch(() => false as const);

		dataUrlCache.set(targetUrl, request);
		return request;
	};

	const { clone, height, cleanup } = await mountResponsiveCloneInIframe(
		element,
		theme,
		captureWidth
	);

	try {
		const isDark = theme === 'dark';
		const backgroundColor = isDark ? '#09090b' : '#ffffff';
		const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent);
		const targetScale = isIOS ? 2.5 : 3;
		const maxCanvasPixels = isIOS ? 16_000_000 : 48_000_000;
		const maxHeightScale = 15000 / Math.max(height, 1);
		const maxAreaScale = Math.sqrt(maxCanvasPixels / Math.max(captureWidth * height, 1));
		const scale = Math.max(
			1.5,
			Math.floor(Math.min(targetScale, maxHeightScale, maxAreaScale) * 100) / 100
		);

		const blob = await domToBlob(clone, {
			type: 'image/png',
			scale,
			width: captureWidth,
			height,
			backgroundColor,
			maximumCanvasSize: 16384,
			fetchFn,
			features: {
				fixSvgXmlDecode: true,
				restoreScrollPosition: false
			},
			filter: (node) => {
				if (node.nodeType === 1) {
					const el = node as Element;
					if (el.getAttribute('data-screenshot-ignore') === 'true') {
						return false;
					}
				}
				return true;
			},
			onCloneNode: (cloned) => {
				if (cloned.nodeType !== 1) return;
				const root = cloned as HTMLElement;

				// Restore horizontal centering on mx-auto containers (modern-screenshot's logical
				// margin-inline-* copy can overwrite computed margin-left/right in Chrome)
				const centeredEls = root.querySelectorAll<HTMLElement>(
					'.mx-auto:not([data-screenshot-content="true"])'
				);
				for (const el of centeredEls) {
					el.style.removeProperty('margin-inline');
					el.style.removeProperty('margin-inline-start');
					el.style.removeProperty('margin-inline-end');
					el.style.marginLeft = 'auto';
					el.style.marginRight = 'auto';
				}

				// Prevent real-mobile foreignObject subpixel font metrics from wrapping single-line
				// badges, filter pills, dates, card-back titles, and footer branding text
				const nowrapEls = root.querySelectorAll<HTMLElement>('[data-screenshot-nowrap="true"]');
				for (const el of nowrapEls) {
					el.style.whiteSpace = 'nowrap';
					el.style.flexShrink = '0';
					el.style.width = 'auto';
					el.style.height = 'auto';
					el.style.removeProperty('inline-size');
					el.style.removeProperty('min-inline-size');
					el.style.removeProperty('max-inline-size');
					el.style.removeProperty('block-size');
					el.style.removeProperty('min-block-size');
					el.style.removeProperty('max-block-size');
				}

				const clonedImgs = root.querySelectorAll<HTMLImageElement>('img');
				for (const img of clonedImgs) {
					img.classList.remove('blur-sm');
					img.style.filter = 'none';
					img.style.opacity = '1';
					if (img.hasAttribute('srcset')) {
						img.removeAttribute('srcset');
					}
				}
			}
		});

		if (!blob) {
			throw new Error('Failed to generate screenshot image');
		}

		const objectUrl = URL.createObjectURL(blob);
		try {
			const link = document.createElement('a');
			link.href = objectUrl;
			link.download = filename;
			document.body.appendChild(link);
			link.click();
			document.body.removeChild(link);
		} finally {
			setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
		}
	} finally {
		cleanup();
	}
}
