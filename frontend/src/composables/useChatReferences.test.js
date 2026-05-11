import { describe, it, expect } from 'vitest'
import { useChatReferences } from './useChatReferences.js'
import { mockReferenceItems } from '../mock/mockReferences.js'

describe('useChatReferences', () => {
    it('caches all references', () => {
        const { handleReferences, references } = useChatReferences()
        handleReferences(mockReferenceItems)

        expect(references.value.size).toBe(mockReferenceItems.length)
        expect(references.value.get(1).chunk_type).toBe('IMAGE')
        expect(references.value.get(2).chunk_type).toBe('TEXT')
    })

    it('builds image mappings for image references', () => {
        const { handleReferences, imageMapping } = useChatReferences()
        handleReferences(mockReferenceItems)

        const expectedImageCount = mockReferenceItems.filter(
            item => item.chunk_type === 'IMAGE' && item.image_alias && item.image_url
        ).length

        expect(imageMapping.value.size).toBe(expectedImageCount)
        expect(imageMapping.value.has('Image 1')).toBe(true)
        expect(imageMapping.value.has('Image 2')).toBe(true)
    })

    it('activateInteraction enables interactive references', () => {
        const { isInteractive, activateInteraction } = useChatReferences()
        expect(isInteractive.value).toBe(false)

        activateInteraction()
        expect(isInteractive.value).toBe(true)
    })

    it('getReference returns the matching reference', () => {
        const { handleReferences, getReference } = useChatReferences()
        handleReferences(mockReferenceItems)

        const ref = getReference(3)
        expect(ref).toBeDefined()
        expect(ref.chunk_type).toBe('IMAGE')
        expect(ref.chunk_bboxes).toHaveLength(1)
    })

    it('getImageUrl returns the mapped image URL', () => {
        const { handleReferences, getImageUrl } = useChatReferences()
        handleReferences(mockReferenceItems)

        const expectedUrl = mockReferenceItems.find(item => item.image_alias === 'Image 1')?.image_url
        expect(getImageUrl('Image 1')).toBe(expectedUrl)
        expect(getImageUrl('Image 99')).toBeUndefined()
    })

    it('groupedByDocument groups references by document', () => {
        const { handleReferences, groupedByDocument } = useChatReferences()
        handleReferences(mockReferenceItems)

        const groups = groupedByDocument.value
        expect(groups).toHaveLength(1)
        expect(groups[0].items).toHaveLength(mockReferenceItems.length)
    })

    it('reset clears all state', () => {
        const { handleReferences, activateInteraction, reset, references, imageMapping, isInteractive } = useChatReferences()
        handleReferences(mockReferenceItems)
        activateInteraction()

        reset()

        expect(references.value.size).toBe(0)
        expect(imageMapping.value.size).toBe(0)
        expect(isInteractive.value).toBe(false)
    })

    it('handleReferences ignores non-array input', () => {
        const { handleReferences, references } = useChatReferences()
        handleReferences(null)
        expect(references.value.size).toBe(0)

        handleReferences(undefined)
        expect(references.value.size).toBe(0)
    })
})
