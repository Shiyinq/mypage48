<script lang="ts">
	interface Props {
		variant?: 'clip' | 'pin' | 'ribbon' | 'bow';
		tone?: 'brass' | 'bronze' | 'crimson' | 'rose' | 'sage' | 'amber';
		size?: 'sm' | 'md';
		class?: string;
	}

	let { variant = 'clip', tone = 'brass', size = 'md', class: className = '' }: Props = $props();

	const uid = Math.random().toString(36).slice(2, 9);

	const pinPalette: Record<
		NonNullable<Props['tone']>,
		{ domeLight: string; domeMid: string; domeDark: string; rim: string }
	> = {
		brass: {
			domeLight: '#f3dd9e',
			domeMid: '#cba052',
			domeDark: '#8c6424',
			rim: '#7c561d'
		},
		bronze: {
			domeLight: '#e4be9c',
			domeMid: '#b57b52',
			domeDark: '#7a4b2c',
			rim: '#6b3f22'
		},
		crimson: {
			domeLight: '#e5867d',
			domeMid: '#bc3a32',
			domeDark: '#7f201b',
			rim: '#a68246'
		},
		rose: {
			domeLight: '#eba3b4',
			domeMid: '#c4566e',
			domeDark: '#863144',
			rim: '#a68246'
		},
		sage: {
			domeLight: '#b3ccb0',
			domeMid: '#688a64',
			domeDark: '#415d3e',
			rim: '#a68246'
		},
		amber: {
			domeLight: '#f2cf8a',
			domeMid: '#c4862d',
			domeDark: '#855514',
			rim: '#8d6628'
		}
	};

	const clipPalette: Record<
		NonNullable<Props['tone']>,
		{ light: string; mid: string; dark: string }
	> = {
		brass: { light: '#eed28e', mid: '#c49645', dark: '#8c6422' },
		bronze: { light: '#dfb490', mid: '#b07852', dark: '#794b2d' },
		crimson: { light: '#e5948d', mid: '#b94840', dark: '#7d2822' },
		rose: { light: '#e5a4b2', mid: '#b96176', dark: '#7d3849' },
		sage: { light: '#b3c9af', mid: '#6e8d6a', dark: '#466143' },
		amber: { light: '#f1cc83', mid: '#c48a2f', dark: '#855917' }
	};

	let pinColors = $derived(pinPalette[tone] ?? pinPalette.brass);
	let clipColors = $derived(clipPalette[tone] ?? clipPalette.brass);
</script>

{#if variant === 'bow'}
	<div aria-hidden="true" class="pointer-events-none select-none z-20 {className}">
		<svg
			width="46"
			height="30"
			viewBox="0 0 46 30"
			fill="none"
			xmlns="http://www.w3.org/2000/svg"
			class="overflow-visible"
		>
			<defs>
				<linearGradient
					id="bow-red-{uid}"
					x1="4"
					y1="2"
					x2="42"
					y2="26"
					gradientUnits="userSpaceOnUse"
				>
					<stop offset="0%" stop-color="#e32744" />
					<stop offset="50%" stop-color="#be1531" />
					<stop offset="100%" stop-color="#960f26" />
				</linearGradient>
				<linearGradient
					id="bow-gold-{uid}"
					x1="18"
					y1="7"
					x2="28"
					y2="17"
					gradientUnits="userSpaceOnUse"
				>
					<stop offset="0%" stop-color="#f7df9d" />
					<stop offset="55%" stop-color="#d4a448" />
					<stop offset="100%" stop-color="#9d7023" />
				</linearGradient>
			</defs>
			<!-- Ribbon tails -->
			<path d="M19 14 L11 27 L16 24.5 L20 28 L22.5 15 Z" fill="#9d1028" />
			<path d="M27 14 L35 27 L30 24.5 L26 28 L23.5 15 Z" fill="#9d1028" />
			<!-- Left & right bow loops -->
			<path
				d="M22 12 C16 4, 4 4.5, 4 12.5 C4 19.5, 15.5 19, 22 13.5 Z"
				fill="url(#bow-red-{uid})"
				stroke="#f2cf82"
				stroke-width="0.9"
			/>
			<path
				d="M24 12 C30 4, 42 4.5, 42 12.5 C42 19.5, 30.5 19, 24 13.5 Z"
				fill="url(#bow-red-{uid})"
				stroke="#f2cf82"
				stroke-width="0.9"
			/>
			<!-- Subtle inner pleat -->
			<path
				d="M19 12.5 L10 11"
				stroke="rgba(255,235,210,0.4)"
				stroke-width="0.8"
				stroke-linecap="round"
			/>
			<path
				d="M27 12.5 L36 11"
				stroke="rgba(255,235,210,0.4)"
				stroke-width="0.8"
				stroke-linecap="round"
			/>
			<!-- Center knot with gold crest gem -->
			<rect
				x="19.5"
				y="8.5"
				width="7"
				height="8"
				rx="2.5"
				fill="url(#bow-gold-{uid})"
				stroke="#8c6018"
				stroke-width="0.6"
			/>
			<path d="M23 10.6 L24.2 12.5 L23 14.4 L21.8 12.5 Z" fill="#fff7e2" />
		</svg>
	</div>
{:else if variant === 'ribbon'}
	<div aria-hidden="true" class="diary-fastener pointer-events-none select-none z-20 {className}">
		<svg
			viewBox="0 0 28 58"
			fill="none"
			xmlns="http://www.w3.org/2000/svg"
			class="w-[20px] h-[42px] sm:w-[26px] sm:h-[54px] overflow-visible"
		>
			<defs>
				<linearGradient
					id="ribbon-body-{uid}"
					x1="2"
					y1="0"
					x2="24"
					y2="0"
					gradientUnits="userSpaceOnUse"
				>
					<stop offset="0%" stop-color="#761b20" />
					<stop offset="32%" stop-color="#b43138" />
					<stop offset="68%" stop-color="#9a242a" />
					<stop offset="100%" stop-color="#69161b" />
				</linearGradient>
				<linearGradient
					id="ribbon-fold-{uid}"
					x1="0"
					y1="0"
					x2="0"
					y2="8"
					gradientUnits="userSpaceOnUse"
				>
					<stop offset="0%" stop-color="#4e1014" stop-opacity="0.7" />
					<stop offset="100%" stop-color="#4e1014" stop-opacity="0" />
				</linearGradient>
			</defs>
			<!-- Soft cast shadow onto paper -->
			<path
				d="M2 3 H24 V52 L13 43.5 L2 52 Z"
				transform="translate(2.2 2.4)"
				fill="rgba(48, 26, 14, 0.22)"
			/>
			<!-- Top lip folded over card edge -->
			<path d="M1 2.5 C1 1.2 2 0.5 3.2 0.5 H22.8 C24 0.5 25 1.2 25 2.5 V4 H1 Z" fill="#5e1419" />
			<!-- Main satin ribbon body with dovetail V-cut -->
			<path d="M2 2 H24 V52 L13 43.5 L2 52 Z" fill="url(#ribbon-body-{uid})" />
			<!-- Subtle fold shadow right under the top edge -->
			<rect x="2" y="2" width="22" height="6.5" fill="url(#ribbon-fold-{uid})" />
			<!-- Fine stitched gold edge threads -->
			<line
				x1="4.8"
				y1="4"
				x2="4.8"
				y2="46.5"
				stroke="rgba(245, 224, 174, 0.52)"
				stroke-width="0.75"
				stroke-dasharray="2 2.2"
				stroke-linecap="round"
			/>
			<line
				x1="21.2"
				y1="4"
				x2="21.2"
				y2="46.5"
				stroke="rgba(245, 224, 174, 0.52)"
				stroke-width="0.75"
				stroke-dasharray="2 2.2"
				stroke-linecap="round"
			/>
			<!-- Tiny embossed gold diamond ornament -->
			<path
				d="M13 31.5 L15.4 34.5 L13 37.5 L10.6 34.5 Z"
				fill="rgba(245, 224, 174, 0.65)"
				stroke="rgba(255, 245, 220, 0.4)"
				stroke-width="0.5"
			/>
		</svg>
	</div>
{:else if variant === 'clip'}
	<div aria-hidden="true" class="diary-fastener pointer-events-none select-none z-20 {className}">
		<svg
			width={size === 'sm' ? 20 : 24}
			height={size === 'sm' ? 38 : 46}
			viewBox="0 0 24 46"
			fill="none"
			xmlns="http://www.w3.org/2000/svg"
			class="overflow-visible"
		>
			<defs>
				<linearGradient
					id="clip-grad-{uid}"
					x1="2"
					y1="2"
					x2="22"
					y2="44"
					gradientUnits="userSpaceOnUse"
				>
					<stop offset="0%" stop-color={clipColors.light} />
					<stop offset="50%" stop-color={clipColors.mid} />
					<stop offset="100%" stop-color={clipColors.dark} />
				</linearGradient>
			</defs>
			<!-- Subtle drop shadow on paper -->
			<path
				d="M17.5 14.5V33.5C17.5 38.47 13.7 42.5 9 42.5C4.3 42.5 0.5 38.47 0.5 33.5V10.5C0.5 6.36 3.63 3 7.5 3C11.37 3 14.5 6.36 14.5 10.5V30.5C14.5 32.71 12.82 34.5 10.75 34.5C8.68 34.5 7 32.71 7 30.5V13.5"
				transform="translate(2.5 2.5)"
				stroke="rgba(54, 34, 18, 0.2)"
				stroke-width="2.4"
				stroke-linecap="round"
			/>
			<!-- Brass wire paperclip -->
			<path
				d="M18.5 14V33.5C18.5 38.47 14.7 42.5 10 42.5C5.3 42.5 1.5 38.47 1.5 33.5V10.5C1.5 6.36 4.63 3 8.5 3C12.37 3 15.5 6.36 15.5 10.5V30.5C15.5 32.71 13.82 34.5 11.75 34.5C9.68 34.5 8 32.71 8 30.5V13.5"
				stroke="url(#clip-grad-{uid})"
				stroke-width="2.2"
				stroke-linecap="round"
			/>
			<!-- Specular wire highlight -->
			<path
				d="M1.8 29V10.5C1.8 6.5 4.8 3.3 8.5 3.3C11.4 3.3 13.9 5.3 14.8 8.2"
				stroke="rgba(255, 250, 235, 0.55)"
				stroke-width="0.85"
				stroke-linecap="round"
			/>
		</svg>
	</div>
{:else}
	<div aria-hidden="true" class="diary-fastener pointer-events-none select-none z-20 {className}">
		<svg
			width={size === 'sm' ? 18 : 22}
			height={size === 'sm' ? 18 : 22}
			viewBox="0 0 24 24"
			fill="none"
			xmlns="http://www.w3.org/2000/svg"
			class="overflow-visible"
		>
			<defs>
				<radialGradient id="pin-dome-{uid}" cx="35%" cy="32%" r="68%">
					<stop offset="0%" stop-color={pinColors.domeLight} />
					<stop offset="55%" stop-color={pinColors.domeMid} />
					<stop offset="100%" stop-color={pinColors.domeDark} />
				</radialGradient>
			</defs>
			<!-- Cast shadow beneath tack -->
			<ellipse cx="13.5" cy="14.2" rx="8.5" ry="7.8" fill="rgba(48, 30, 14, 0.24)" />
			<!-- Metallic outer bezel -->
			<circle cx="11.5" cy="11.5" r="8.8" fill={pinColors.rim} />
			<!-- Enamel / brass dome -->
			<circle cx="11.5" cy="11.5" r="7.4" fill="url(#pin-dome-{uid})" />
			<!-- Inner embossed ring -->
			<circle cx="11.5" cy="11.5" r="5.6" stroke="rgba(255, 250, 238, 0.28)" stroke-width="0.7" />
			<!-- Soft specular glint -->
			<ellipse
				cx="9"
				cy="8.6"
				rx="2.3"
				ry="1.4"
				transform="rotate(-28 9 8.6)"
				fill="rgba(255, 255, 255, 0.55)"
			/>
		</svg>
	</div>
{/if}
