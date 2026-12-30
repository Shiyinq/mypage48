import { client } from './client';
import { logger } from '$lib/utils/logger';
import type { AnalyzeTicketsResponse } from '../types';

export const extractTicketData = async (base64Image: string): Promise<AnalyzeTicketsResponse> => {
	try {
		return await client<AnalyzeTicketsResponse>('/llm/analyze-ticket', {
			method: 'POST',
			body: { image: base64Image }
		});
	} catch (error) {
		logger.error('Error extracting ticket data', error, { context: 'LLMInterface' });
		throw error;
	}
};
