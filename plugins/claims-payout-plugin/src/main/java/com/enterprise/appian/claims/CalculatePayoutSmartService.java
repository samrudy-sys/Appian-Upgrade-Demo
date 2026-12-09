package com.enterprise.appian.claims;

import com.appiancorp.suiteapi.common.exceptions.SmartServiceException;
import com.appiancorp.suiteapi.content.ContentService;
import com.appiancorp.suiteapi.process.framework.AppianSmartService;
import com.appiancorp.suiteapi.process.framework.ProcessExecutionService;

import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.util.Base64;

/**
 * Custom Appian Smart Service that parses a claim assessment document,
 * reads the policy deductible from process variables, and computes net payout.
 */
public class CalculatePayoutSmartService extends AppianSmartService {

    private final ContentService contentService;
    private final ProcessExecutionService processExecutionService;

    private Long claimDocumentId;
    private Long processId;

    private BigDecimal netPayoutAmount;
    private String auditToken;

    public CalculatePayoutSmartService(
            ContentService contentService,
            ProcessExecutionService processExecutionService) {
        this.contentService = contentService;
        this.processExecutionService = processExecutionService;
    }

    public void setClaimDocumentId(Long claimDocumentId) {
        this.claimDocumentId = claimDocumentId;
    }

    public void setProcessId(Long processId) {
        this.processId = processId;
    }

    public BigDecimal getNetPayoutAmount() {
        return netPayoutAmount;
    }

    public String getAuditToken() {
        return auditToken;
    }

    @Override
    public void run() throws SmartServiceException {
        if (claimDocumentId == null || processId == null) {
            throw new SmartServiceException("claimDocumentId and processId are required");
        }

        // JAVA-001: Deprecated in Appian 24.2, removed in 25.1
        byte[] rawDoc = contentService.downloadLegacy(claimDocumentId);
        if (rawDoc == null || rawDoc.length == 0) {
            throw new SmartServiceException("Claim document is empty: " + claimDocumentId);
        }

        String docText = new String(rawDoc, StandardCharsets.UTF_8).trim();
        BigDecimal grossAmount = new BigDecimal(docText);

        // JAVA-002: Deprecated in Appian 24.1, removed in 25.1
        Object deductibleObj = processExecutionService.getProcessVariableLegacy(processId, "policyDeductible");
        BigDecimal deductible = deductibleObj instanceof BigDecimal
                ? (BigDecimal) deductibleObj
                : BigDecimal.ZERO;

        BigDecimal computed = grossAmount.subtract(deductible);
        this.netPayoutAmount = computed.compareTo(BigDecimal.ZERO) < 0 ? BigDecimal.ZERO : computed;

        String payload = processId + ":" + claimDocumentId + ":" + this.netPayoutAmount.toPlainString();
        this.auditToken = Base64.getEncoder().encodeToString(payload.getBytes(StandardCharsets.UTF_8));
    }
}
