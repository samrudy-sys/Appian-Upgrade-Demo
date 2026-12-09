package com.appiancorp.suiteapi.content;

public interface ContentService {
    /**
     * @deprecated Removed in Appian 25.1. Use {@link #getDocumentContent(Long)} instead.
     */
    @Deprecated(forRemoval = true, since = "24.2")
    byte[] downloadLegacy(Long documentId);

    /**
     * Appian 25.1 supported API for retrieving document bytes.
     */
    byte[] getDocumentContent(Long documentId);
}
