const DESKTOP_CAPTURE_WIDTH = 1160;
const externalStylesheetCache = new Map<string, Promise<string | null>>();

export type ScreenshotTheme = 'light' | 'dark';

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

async function waitForImages(root: HTMLElement, timeoutMs = 4000): Promise<void> {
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

async function mountDesktopCloneInIframe(
	sourceEl: HTMLElement,
	theme: ScreenshotTheme
): Promise<{ clone: HTMLElement; height: number; cleanup: () => void }> {
	const iframe = document.createElement('iframe');
	iframe.setAttribute('aria-hidden', 'true');
	iframe.tabIndex = -1;
	iframe.style.position = 'fixed';
	iframe.style.top = '0';
	iframe.style.left = '-10000px';
	iframe.style.width = `${DESKTOP_CAPTURE_WIDTH}px`;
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
		iframeDoc.write('<!DOCTYPE html><html><head></head><body></body></html>');
		iframeDoc.close();

		// Apply the chosen theme (light/dark) exclusively inside the offscreen capture iframe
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

		// Copy all stylesheets and inline styles so Tailwind responsive breakpoints evaluate at desktop width.
		// Inline cross-origin stylesheets (e.g. Google Fonts Poppins) into <style> tags so their
		// CSSStyleSheet.cssRules are always readable by modern-screenshot for @font-face embedding.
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

		// Disable CSS animations/transitions in the offscreen capture iframe so
		// classes like animate-fade-in never restart from opacity: 0 on clone
		const freezeStyle = iframeDoc.createElement('style');
		freezeStyle.textContent = `
			*, *::before, *::after {
				animation: none !important;
				transition: none !important;
			}
		`;
		iframeDoc.head.appendChild(freezeStyle);

		const bodyFontFamily = window.getComputedStyle(document.body).fontFamily;
		iframeDoc.body.style.margin = '0';
		iframeDoc.body.style.padding = '0';
		iframeDoc.body.style.width = `${DESKTOP_CAPTURE_WIDTH}px`;
		iframeDoc.body.style.overflow = 'hidden';
		if (bodyFontFamily) {
			iframeDoc.body.style.fontFamily = bodyFontFamily;
		}

		const clone = iframeDoc.importNode(sourceEl, true) as HTMLElement;
		clone.style.width = `${DESKTOP_CAPTURE_WIDTH}px`;
		clone.style.minWidth = `${DESKTOP_CAPTURE_WIDTH}px`;
		clone.style.minHeight = '0';
		clone.style.height = 'auto';
		if (bodyFontFamily) {
			clone.style.fontFamily = bodyFontFamily;
		}

		// Remove ignored blocks (e.g. Private Preview banner) before measuring height
		const ignored = clone.querySelectorAll('[data-screenshot-ignore="true"]');
		for (const el of ignored) {
			el.remove();
		}

		// Tighten side and bottom whitespace ONLY in the downloaded screenshot (live FE unchanged)
		const contentEl = clone.querySelector<HTMLElement>('[data-screenshot-content="true"]');
		if (contentEl) {
			contentEl.classList.remove('animate-fade-in');
			contentEl.style.opacity = '1';
			contentEl.style.position = 'relative';
			contentEl.style.zIndex = '10';
			contentEl.style.maxWidth = 'none';
			contentEl.style.paddingTop = '28px';
			contentEl.style.paddingRight = '28px';
			contentEl.style.paddingBottom = '24px';
			contentEl.style.paddingLeft = '28px';
		}

		const footerEl = clone.querySelector<HTMLElement>('[data-screenshot-footer="true"]');
		if (footerEl) {
			footerEl.style.marginTop = '24px';
			footerEl.style.paddingBottom = '0';
		}

		// Convert fixed AppBackground layers to absolute so they stretch cleanly across full height
		const fixedBgs = clone.querySelectorAll<HTMLElement>('.fixed.inset-0');
		for (const bg of fixedBgs) {
			bg.style.position = 'absolute';
			bg.style.top = '0';
			bg.style.right = '0';
			bg.style.bottom = '0';
			bg.style.left = '0';
			bg.style.width = '100%';
			bg.style.height = '100%';
			bg.style.zIndex = '0';
		}

		// Ensure cloned images use full-res src without srcset downgrade or progressive blur
		const preCloneImgs = clone.querySelectorAll<HTMLImageElement>('img');
		for (const img of preCloneImgs) {
			img.classList.remove('blur-sm');
			img.style.filter = 'none';
			if (img.hasAttribute('srcset')) {
				img.removeAttribute('srcset');
			}
		}

		iframeDoc.body.appendChild(clone);
		// Trigger layout before fonts.ready so the iframe actually starts loading @font-face weights used by clone
		void clone.offsetHeight;

		if (iframeDoc.fonts?.ready) {
			await iframeDoc.fonts.ready;
		}
		await waitForImages(clone);
		await nextFrame(iframeWin);
		await nextFrame(iframeWin);

		// Prevent SVG foreignObject subpixel rounding (especially on mobile browsers) from wrapping
		// single-line headings, icon+text pills, and short labels (e.g. "64 / 58 Member", "MOST MET IN THEATER")
		const singleLineCandidates = clone.querySelectorAll<HTMLElement>('h1, h2, h3, h4, p, span, a');
		for (const el of singleLineCandidates) {
			const hasNonSvgChildren = Array.from(el.children).some(
				(child) => child.tagName.toLowerCase() !== 'svg'
			);
			if (hasNonSvgChildren && el.tagName !== 'H1' && el.tagName !== 'H2' && el.tagName !== 'H3') {
				continue;
			}
			const cs = iframeWin.getComputedStyle(el);
			if (cs.display === 'none') continue;
			const rect = el.getBoundingClientRect();
			const fontSize = parseFloat(cs.fontSize) || 14;
			const lineHeight = parseFloat(cs.lineHeight) || fontSize * 1.25;
			const isSingleLine = rect.height > 0 && rect.height <= lineHeight * 1.45;
			if (cs.whiteSpace === 'nowrap' || isSingleLine) {
				el.style.whiteSpace = 'nowrap';
				const isShrinkToFit =
					cs.display === 'inline' ||
					cs.display === 'inline-flex' ||
					cs.display === 'inline-block' ||
					(cs.display === 'flex' && cs.justifyContent !== 'space-between');
				if (cs.overflowX !== 'hidden' && isShrinkToFit) {
					el.setAttribute('data-screenshot-nowrap', 'true');
				}
			}
		}

		await nextFrame(iframeWin);

		const measuredHeight = Math.ceil(
			Math.max(clone.scrollHeight, clone.getBoundingClientRect().height)
		);
		iframe.style.height = `${measuredHeight}px`;
		clone.style.height = `${measuredHeight}px`;
		await nextFrame(iframeWin);

		return { clone, height: measuredHeight, cleanup };
	} catch (error) {
		cleanup();
		throw error;
	}
}

export async function capturePublicProfileScreenshot(
	element: HTMLElement,
	filename: string,
	theme: ScreenshotTheme = 'light'
): Promise<void> {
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

	const { clone, height, cleanup } = await mountDesktopCloneInIframe(element, theme);

	try {
		const isDark = theme === 'dark';
		const wrappedStyle = element.getAttribute('data-wrapped-style') || 'default';
		const backgroundColor =
			wrappedStyle === 'diary'
				? isDark
					? '#1a1512'
					: '#f6efe2'
				: wrappedStyle === 'magazine'
					? isDark
						? '#101012'
						: '#f8f7f3'
					: wrappedStyle === 'receipt'
						? isDark
							? '#111113'
							: '#e6e4de'
						: wrappedStyle === 'idol'
							? isDark
								? '#170b10'
								: '#fdf5f6'
							: isDark
								? '#09090b'
								: '#ffffff';
		const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent);
		// Render at crisp 3x resolution (~3480px wide) so zooming stays sharp,
		// bounded by browser canvas memory/dimension limits (stricter on iOS WebKit)
		const targetScale = isIOS ? 2.5 : 3;
		const maxCanvasPixels = isIOS ? 16_000_000 : 48_000_000;
		const maxHeightScale = 15000 / Math.max(height, 1);
		const maxAreaScale = Math.sqrt(maxCanvasPixels / Math.max(DESKTOP_CAPTURE_WIDTH * height, 1));
		const scale = Math.max(
			1.5,
			Math.floor(Math.min(targetScale, maxHeightScale, maxAreaScale) * 100) / 100
		);

		const blob = await domToBlob(clone, {
			type: 'image/png',
			scale,
			width: DESKTOP_CAPTURE_WIDTH,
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

				// Prevent copied subpixel width on single-line headings/labels from wrapping or clipping
				const nowrapEls = root.querySelectorAll<HTMLElement>('[data-screenshot-nowrap="true"]');
				for (const el of nowrapEls) {
					el.style.whiteSpace = 'nowrap';
					el.style.width = 'auto';
					el.style.maxWidth = 'none';
				}

				// Ensure all cloned images render sharply without progressive blur or srcset mismatch
				const clonedImgs = root.querySelectorAll<HTMLImageElement>('img');
				for (const img of clonedImgs) {
					img.classList.remove('blur-sm');
					img.style.filter = 'none';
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
