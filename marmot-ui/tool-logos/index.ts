// Logos Marmot does not ship. Dagu: dagucloud/dagu, assets/images/brand-mark.png. dlt: dlt-hub/dlt, docs/website/static/img/dlthub-logo.png.
import { registerProviders } from '@marmotdata/icons';
import dagu from './dagu.png?inline';
import dlt from './dlt.png?inline';

const mark = (name: string, url: string, width: number, height: number, imageWidth = width) => ({
	name,
	light: { body: `<image href="${url}" width="${imageWidth}" height="${height}"/>`, width, height }
});

// The dlt file is the "dltHub" wordmark; the view box keeps only "dlt".
registerProviders({ dagu: mark('Dagu', dagu, 512, 512), dlt: mark('dlt', dlt, 312, 243, 827) });
