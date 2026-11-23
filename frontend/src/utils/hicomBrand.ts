// Hicom Books branding. Every product name, docs link and source link the app shows comes from here.

export const PRODUCT_NAME = 'Hicom Books';
export const DOCS_BASE_URL = 'https://docs.hicomsystem.com/books/';
export const SOURCE_URL = 'https://github.com/Bryantant/hicom-books';

/**
 * The folder (group) of each docs page. The docs space `books` on docs.hicomsystem.com keeps its pages
 * in groups, so a page lives at `<base><group>/<page>`. Page slugs match the upstream docs slugs.
 */
const DOCS_GROUPS: Record<string, string> = {
  'getting-started': 'memulai',
  'roles-and-permissions': 'memulai',
  'chart-of-accounts': 'memulai',
  'setup-opening-balances': 'memulai',
  'create-initial-entries': 'memulai',
  'import-wizard': 'memulai',
  'quick-search': 'memulai',
  'using-on-a-phone': 'memulai',
  'accounting-basics': 'dasar',
  dashboard: 'dasar',
  lead: 'transaksi',
  'sales-quotes': 'transaksi',
  'sales-invoices': 'transaksi',
  'purchase-invoices': 'transaksi',
  payments: 'transaksi',
  'journal-entries': 'transaksi',
  'point-of-sale': 'transaksi',
  'discount-accounting': 'transaksi',
  'multi-currency-invoicing': 'transaksi',
  'loyalty-program': 'transaksi',
  'master-data': 'master-data',
  items: 'master-data',
  party: 'master-data',
  taxes: 'master-data',
  'price-list': 'master-data',
  'pricing-rule': 'master-data',
  'coupon-code': 'master-data',
  reports: 'laporan',
  'trial-balance': 'laporan',
  'general-ledger': 'laporan',
  'balance-sheet': 'laporan',
  'profit-and-loss-statement': 'laporan',
  'gst-reports': 'laporan',
  'introduction-to-inventory': 'persediaan',
  'inventory-settings': 'persediaan',
  'stock-movement': 'persediaan',
  'purchase-receipt': 'persediaan',
  shipment: 'persediaan',
  'serial-number': 'persediaan',
  batches: 'persediaan',
  'stock-ledger': 'persediaan',
  'stock-balance': 'persediaan',
  settings: 'pengaturan',
  'print-templates': 'pengaturan',
  'customize-form': 'pengaturan',
  'number-series': 'pengaturan',
};

// Old upstream slugs that the app still names in a few places.
const DOCS_ALIASES: Record<string, string> = {
  'getting-started-with-frappe-books': 'getting-started',
  introduction: 'lead',
  'transactional-entries': 'point-of-sale',
};

/**
 * The docs page for an app docs path, such as `books`, `books/sales-invoices` or
 * `books/create-initial-entries#add-taxes`. Anchors are dropped: the headings of the docs are
 * Indonesian, so an English anchor would not match. A path with no known page opens the docs home.
 */
export function getDocsUrl(appPath = ''): string {
  const page = appPath.replace(/^books(\/|$)/, '').split('#')[0];
  const slug = DOCS_ALIASES[page] ?? page;
  const group = DOCS_GROUPS[slug];
  return group ? `${DOCS_BASE_URL}${group}/${slug}` : DOCS_BASE_URL;
}
