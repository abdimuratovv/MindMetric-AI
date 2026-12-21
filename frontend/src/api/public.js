import { api } from './client.js';

/** Welcome screen — {{ welcomeStats }}. No auth required. */
// notice=1: this page shows the “demo data” notice, so it may be sent demo numbers.
export const getPublicStats = () => api.get('/public/stats/?notice=1');
