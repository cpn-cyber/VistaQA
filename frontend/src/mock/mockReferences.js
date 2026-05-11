const MOCK_DOC_ID = 'doc-001-attention'
const MOCK_FILE_NAME = 'attention-is-all-you-need.pdf'
const BUCKET_BASE = 'http://127.0.0.1:9000/vistaqa-documents'

/**
 * Mock documents returned by the backend for reference rendering tests.
 * @type {Array<{doc_id: string, file_name: string, file_type: string, summary: string, owner: string}>}
 */
export const mockRetrievedDocuments = [
    {
        doc_id: MOCK_DOC_ID,
        file_name: MOCK_FILE_NAME,
        file_type: 'PDF',
        summary: 'Sample paper used to verify VistaQA reference grouping.',
        owner: '@user'
    }
]

export const mockStreamContent = [
    'VistaQA found the attention overview in the referenced PDF. ',
    'The figure shows how query, key, and value vectors are combined, ',
    'while the cited table summarizes the model comparison.'
].join('')

/**
 * @typedef {Object} ChunkBbox
 * @property {number} page
 * @property {number[]} bbox
 */

/**
 * @typedef {Object} ReferenceItem
 * @property {number} ref_id
 * @property {string} chunk_id
 * @property {string} chunk_type
 * @property {string} content
 * @property {string} retrieval_text
 * @property {string} doc_id
 * @property {string} file_name
 * @property {ChunkBbox[]} chunk_bboxes
 * @property {string|null} image_alias
 * @property {string|null} image_url
 */
export const mockReferenceItems = [
    {
        ref_id: 1,
        chunk_id: 'chunk-image-001',
        chunk_type: 'IMAGE',
        content: `${BUCKET_BASE}/kbs/demo/images/attention-overview.jpg`,
        retrieval_text: 'Scaled dot-product attention overview diagram.',
        doc_id: MOCK_DOC_ID,
        file_name: MOCK_FILE_NAME,
        chunk_bboxes: [
            { page: 3, bbox: [170.5, 69.0, 467.5, 242.0] }
        ],
        image_alias: 'Image 1',
        image_url: `${BUCKET_BASE}/kbs/demo/images/attention-overview.jpg`
    },
    {
        ref_id: 2,
        chunk_id: 'chunk-text-001',
        chunk_type: 'TEXT',
        content: 'Self-attention relates different positions of a sequence to compute a representation.',
        retrieval_text: 'Self-attention relates different positions of a sequence.',
        doc_id: MOCK_DOC_ID,
        file_name: MOCK_FILE_NAME,
        chunk_bboxes: [
            { page: 1, bbox: [105.0, 492.0, 506.0, 537.0] },
            { page: 1, bbox: [105.0, 541.0, 506.5, 575.0] }
        ],
        image_alias: null,
        image_url: null
    },
    {
        ref_id: 3,
        chunk_id: 'chunk-image-002',
        chunk_type: 'IMAGE',
        content: `${BUCKET_BASE}/kbs/demo/images/attention-heads.jpg`,
        retrieval_text: 'Attention heads highlight dependencies between words in a sentence.',
        doc_id: MOCK_DOC_ID,
        file_name: MOCK_FILE_NAME,
        chunk_bboxes: [
            { page: 12, bbox: [116.5, 100.0, 504.0, 300.5] }
        ],
        image_alias: 'Image 2',
        image_url: `${BUCKET_BASE}/kbs/demo/images/attention-heads.jpg`
    },
    {
        ref_id: 4,
        chunk_id: 'chunk-table-001',
        chunk_type: 'TABLE',
        content: 'Model quality comparison table.',
        retrieval_text: 'Comparison table for model variants.',
        doc_id: MOCK_DOC_ID,
        file_name: MOCK_FILE_NAME,
        chunk_bboxes: [
            { page: 5, bbox: [90.0, 120.0, 510.0, 330.0] }
        ],
        image_alias: null,
        image_url: null
    }
]
