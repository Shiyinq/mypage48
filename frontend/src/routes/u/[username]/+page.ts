import { browser } from '$app/environment';
import { error } from '@sveltejs/kit';
import type { PageLoad } from './$types';
import { API_BASE, client } from '$lib/apis/client';
import type { PublicProfileData } from '$lib/types';
import { logger } from '$lib/utils/logger';

export const load: PageLoad = async ({ params, fetch }) => {
	const { username } = params;
	const endpoint = `/u/${encodeURIComponent(username)}`;

	if (browser) {
		try {
			const profile = await client<PublicProfileData>(endpoint);
			return {
				profile,
				username,
				needsClientAuth: false
			};
		} catch (err) {
			const e = err as { status?: number; message?: string };
			if (e.status === 404) {
				throw error(404, {
					message: 'User not found or profile is private'
				});
			}
			logger.error('Could not load profile', err, { context: 'PublicProfileLoad' });
			throw error(e.status || 500, 'Could not load profile');
		}
	}

	try {
		const res = await fetch(`${API_BASE}${endpoint}`);

		if (res.status === 404) {
			// Defer to client check in case the logged-in owner is previewing their private profile
			return {
				profile: null as PublicProfileData | null,
				username,
				needsClientAuth: true
			};
		}

		if (!res.ok) {
			throw error(res.status, 'Failed to load profile');
		}

		const profile: PublicProfileData = await res.json();
		return {
			profile,
			username,
			needsClientAuth: false
		};
	} catch (err) {
		const e = err as { status?: number; message?: string };
		if (e.status) throw e;
		logger.error('Could not load profile', err, { context: 'PublicProfileLoad' });
		throw error(500, 'Could not load profile');
	}
};
