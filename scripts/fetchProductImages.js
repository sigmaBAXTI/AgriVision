#!/usr/bin/env node

const fs = require('node:fs');
const path = require('node:path');

const DEFAULT_FALLBACK_IMAGE = 'https://upload.wikimedia.org/wikipedia/commons/thumb/a/ac/No_image_available.svg/600px-No_image_available.svg.png';
const DEFAULT_RATE_MS = 1000;
const DEFAULT_RETRIES = 3;
const DEFAULT_SIZE = 600;

function sleep(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
}

function log(message) {
    const ts = new Date().toISOString();
    console.log(`[${ts}] ${message}`);
}

function ensureDir(filePath) {
    const dir = path.dirname(filePath);
    fs.mkdirSync(dir, { recursive: true });
}

function parseArgs(argv) {
    const options = {
        input: null,
        output: null,
        overwrite: false,
        provider: 'wikimedia',
        rateMs: DEFAULT_RATE_MS,
        retries: DEFAULT_RETRIES,
        size: DEFAULT_SIZE,
        fallbackUrl: DEFAULT_FALLBACK_IMAGE,
    };

    for (let index = 2; index < argv.length; index += 1) {
        const arg = argv[index];

        if (arg === '--overwrite') {
            options.overwrite = true;
            continue;
        }

        const nextValue = argv[index + 1];
        if (!nextValue || nextValue.startsWith('--')) {
            continue;
        }

        if (arg === '--in' || arg === '--input') {
            options.input = nextValue;
            index += 1;
            continue;
        }
        if (arg === '--out' || arg === '--output') {
            options.output = nextValue;
            index += 1;
            continue;
        }
        if (arg === '--provider') {
            options.provider = nextValue.toLowerCase();
            index += 1;
            continue;
        }
        if (arg === '--rate-ms') {
            options.rateMs = Math.max(0, Number(nextValue) || DEFAULT_RATE_MS);
            index += 1;
            continue;
        }
        if (arg === '--retries') {
            options.retries = Math.max(0, Number(nextValue) || DEFAULT_RETRIES);
            index += 1;
            continue;
        }
        if (arg === '--size') {
            const size = Number(nextValue) || DEFAULT_SIZE;
            options.size = size >= 600 ? 600 : 300;
            index += 1;
            continue;
        }
        if (arg === '--fallback-url') {
            options.fallbackUrl = nextValue;
            index += 1;
        }
    }

    return options;
}

function readDotEnv(filePath) {
    if (!fs.existsSync(filePath)) {
        return;
    }
    const content = fs.readFileSync(filePath, 'utf8');
    const lines = content.split(/\r?\n/);
    for (const line of lines) {
        const trimmed = line.trim();
        if (!trimmed || trimmed.startsWith('#')) {
            continue;
        }
        const separator = trimmed.indexOf('=');
        if (separator < 0) {
            continue;
        }
        const key = trimmed.slice(0, separator).trim();
        let value = trimmed.slice(separator + 1).trim();
        if ((value.startsWith('"') && value.endsWith('"')) || (value.startsWith("'") && value.endsWith("'"))) {
            value = value.slice(1, -1);
        }
        if (!(key in process.env)) {
            process.env[key] = value;
        }
    }
}

function parseCsvLine(line) {
    const result = [];
    let current = '';
    let inQuotes = false;

    for (let index = 0; index < line.length; index += 1) {
        const char = line[index];

        if (char === '"') {
            const nextChar = line[index + 1];
            if (inQuotes && nextChar === '"') {
                current += '"';
                index += 1;
            } else {
                inQuotes = !inQuotes;
            }
            continue;
        }

        if (char === ',' && !inQuotes) {
            result.push(current);
            current = '';
            continue;
        }

        current += char;
    }

    result.push(current);
    return result;
}

function csvEscape(value) {
    const stringValue = value == null ? '' : String(value);
    if (/[",\n\r]/.test(stringValue)) {
        return `"${stringValue.replace(/"/g, '""')}"`;
    }
    return stringValue;
}

function parseCsv(content) {
    const lines = content.split(/\r?\n/).filter((line) => line.length > 0);
    if (lines.length === 0) {
        return [];
    }
    const headers = parseCsvLine(lines[0]);
    return lines.slice(1).map((line) => {
        const columns = parseCsvLine(line);
        const row = {};
        headers.forEach((header, index) => {
            row[header] = columns[index] ?? '';
        });
        return row;
    });
}

function toCsv(rows, preferredHeaders) {
    if (!rows.length) {
        return '';
    }

    const allKeys = new Set(preferredHeaders || []);
    for (const row of rows) {
        Object.keys(row).forEach((key) => allKeys.add(key));
    }

    const headers = [...allKeys];
    const lines = [headers.map(csvEscape).join(',')];

    for (const row of rows) {
        const line = headers.map((header) => csvEscape(row[header])).join(',');
        lines.push(line);
    }

    return lines.join('\n');
}

function resolveDefaultInput(rootDir) {
    const candidates = [
        path.join(rootDir, 'data', 'products.json'),
        path.join(rootDir, 'data', 'products.csv'),
        path.join(rootDir, 'dataset', 'agrivision_mock_data', 'products.csv'),
        path.join(rootDir, 'dataset', 'agrivision_mock_data', 'agrivision_mock_data.json'),
    ];

    return candidates.find((candidate) => fs.existsSync(candidate)) || candidates[0];
}

function readDataset(inputPath) {
    const extension = path.extname(inputPath).toLowerCase();
    const raw = fs.readFileSync(inputPath, 'utf8');

    if (extension === '.csv') {
        const rows = parseCsv(raw);
        const headers = raw.split(/\r?\n/)[0] ? parseCsvLine(raw.split(/\r?\n/)[0]) : [];
        return {
            type: 'csv',
            rows,
            headers,
            root: null,
        };
    }

    const data = JSON.parse(raw);
    if (Array.isArray(data)) {
        return {
            type: 'json-array',
            rows: data,
            headers: null,
            root: data,
        };
    }

    if (data && Array.isArray(data.products)) {
        return {
            type: 'json-products',
            rows: data.products,
            headers: null,
            root: data,
        };
    }

    throw new Error('Unsupported JSON format. Expected array or { products: [] }.');
}

function writeDataset(dataset, outputPath) {
    const extension = path.extname(outputPath).toLowerCase();

    if (extension === '.csv') {
        const csv = toCsv(dataset.rows, dataset.headers || undefined);
        fs.writeFileSync(outputPath, csv, 'utf8');
        return;
    }

    let payload;
    if (dataset.type === 'json-products') {
        payload = { ...dataset.root, products: dataset.rows };
    } else if (dataset.type === 'json-array') {
        payload = dataset.rows;
    } else {
        payload = dataset.rows;
    }
    fs.writeFileSync(outputPath, JSON.stringify(payload, null, 2), 'utf8');
}

function getProductName(product) {
    return product.name || product.title || product.product_name || product.product || '';
}

function getProductId(product, index) {
    return product.id || product.product_id || `row-${index + 1}`;
}

async function fetchWithRetry(url, options, retries) {
    let attempt = 0;
    let lastError = null;

    while (attempt <= retries) {
        try {
            const response = await fetch(url, options);
            if (!response.ok) {
                const text = await response.text();
                const shouldRetry = response.status === 429 || response.status >= 500;
                if (!shouldRetry || attempt === retries) {
                    throw new Error(`HTTP ${response.status}: ${text.slice(0, 250)}`);
                }
                await sleep(500 * (2 ** attempt));
                attempt += 1;
                continue;
            }
            return response;
        } catch (error) {
            lastError = error;
            if (attempt === retries) {
                throw lastError;
            }
            await sleep(500 * (2 ** attempt));
            attempt += 1;
        }
    }

    throw lastError || new Error('Unknown fetch error');
}

async function searchWikimedia(query, size, retries) {
    const url = `https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&generator=search&gsrnamespace=6&gsrlimit=1&gsrsearch=${encodeURIComponent(query)}&prop=imageinfo&iiprop=url&iiurlwidth=${size}&iiurlheight=${size}`;
    const response = await fetchWithRetry(url, { method: 'GET' }, retries);
    const data = await response.json();
    const pages = data?.query?.pages ? Object.values(data.query.pages) : [];
    const firstPage = pages[0];
    const imageInfo = firstPage?.imageinfo?.[0];
    return imageInfo?.thumburl || imageInfo?.url || null;
}

async function searchUnsplash(query, apiKey, retries) {
    const url = `https://api.unsplash.com/search/photos?query=${encodeURIComponent(query)}&per_page=1&page=1&orientation=squarish`;
    const response = await fetchWithRetry(
        url,
        {
            method: 'GET',
            headers: { Authorization: `Client-ID ${apiKey}` },
        },
        retries,
    );
    const data = await response.json();
    return data?.results?.[0]?.urls?.small || data?.results?.[0]?.urls?.regular || null;
}

async function searchPexels(query, apiKey, retries) {
    const url = `https://api.pexels.com/v1/search?query=${encodeURIComponent(query)}&per_page=1&orientation=square`;
    const response = await fetchWithRetry(
        url,
        {
            method: 'GET',
            headers: { Authorization: apiKey },
        },
        retries,
    );
    const data = await response.json();
    const src = data?.photos?.[0]?.src;
    return src?.medium || src?.large || src?.small || null;
}

function pickProvider(requestedProvider) {
    const provider = (requestedProvider || 'wikimedia').toLowerCase();
    const unsplashKey = process.env.UNSPLASH_API_KEY;
    const pexelsKey = process.env.PEXELS_API_KEY;

    if (provider === 'auto') {
        if (unsplashKey) return { name: 'unsplash', key: unsplashKey };
        if (pexelsKey) return { name: 'pexels', key: pexelsKey };
        return { name: 'wikimedia', key: null };
    }

    if (provider === 'unsplash') {
        return unsplashKey
            ? { name: 'unsplash', key: unsplashKey }
            : { name: 'wikimedia', key: null };
    }
    if (provider === 'pexels') {
        return pexelsKey
            ? { name: 'pexels', key: pexelsKey }
            : { name: 'wikimedia', key: null };
    }

    return { name: 'wikimedia', key: null };
}

async function resolveImageUrl(query, provider, size, retries) {
    if (provider.name === 'unsplash') {
        return searchUnsplash(query, provider.key, retries);
    }
    if (provider.name === 'pexels') {
        return searchPexels(query, provider.key, retries);
    }
    return searchWikimedia(query, size, retries);
}

function maybeBackup(originalPath) {
    const timestamp = new Date().toISOString().replace(/[.:]/g, '-');
    const backupPath = `${originalPath}.bak.${timestamp}`;
    fs.copyFileSync(originalPath, backupPath);
    return backupPath;
}

async function main() {
    const rootDir = path.resolve(__dirname, '..');
    readDotEnv(path.join(rootDir, '.env'));
    readDotEnv(path.join(rootDir, '.env.local'));
    readDotEnv(path.join(rootDir, 'mobile', '.env'));

    const args = parseArgs(process.argv);
    const inputPath = path.resolve(rootDir, args.input || resolveDefaultInput(rootDir));
    const outputPath = args.overwrite
        ? inputPath
        : path.resolve(rootDir, args.output || path.join('data', 'products.withImages.json'));

    if (!fs.existsSync(inputPath)) {
        throw new Error(`Input file not found: ${inputPath}`);
    }

    const provider = pickProvider(args.provider);
    const dataset = readDataset(inputPath);

    log(`Input: ${path.relative(rootDir, inputPath)}`);
    log(`Output: ${path.relative(rootDir, outputPath)}`);
    log(`Provider: ${provider.name}`);
    log(`Rows: ${dataset.rows.length}`);

    if (args.overwrite) {
        const backupPath = maybeBackup(inputPath);
        log(`Backup created: ${path.relative(rootDir, backupPath)}`);
    }

    for (let index = 0; index < dataset.rows.length; index += 1) {
        const product = dataset.rows[index];
        const productName = getProductName(product);
        const productId = getProductId(product, index);

        if (!productName) {
            product.image_url = product.image_url || args.fallbackUrl;
            log(`[${index + 1}/${dataset.rows.length}] ${productId}: missing name, fallback set`);
            continue;
        }

        const query = `${productName} agriculture`;

        try {
            const imageUrl = await resolveImageUrl(query, provider, args.size, args.retries);
            product.image_url = imageUrl || args.fallbackUrl;
            const source = imageUrl ? provider.name : 'fallback';
            log(`[${index + 1}/${dataset.rows.length}] ${productId}: ${source}`);
        } catch (error) {
            product.image_url = args.fallbackUrl;
            log(`[${index + 1}/${dataset.rows.length}] ${productId}: fallback (${error.message})`);
        }

        if (index < dataset.rows.length - 1 && args.rateMs > 0) {
            await sleep(args.rateMs);
        }
    }

    ensureDir(outputPath);
    writeDataset(dataset, outputPath);
    log('Completed ✅');
}

main().catch((error) => {
    console.error(error);
    process.exit(1);
});
