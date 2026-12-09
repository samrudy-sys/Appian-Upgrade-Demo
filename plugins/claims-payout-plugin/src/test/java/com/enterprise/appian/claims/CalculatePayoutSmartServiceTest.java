package com.enterprise.appian.claims;

import com.appiancorp.suiteapi.content.ContentService;
import com.appiancorp.suiteapi.process.framework.ProcessExecutionService;

import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;

public class CalculatePayoutSmartServiceTest {

    private static ContentService stubContentService(final String amountText) {
        return new ContentService() {
            @Override
            public byte[] downloadLegacy(Long documentId) {
                return amountText.getBytes(StandardCharsets.UTF_8);
            }

            @Override
            public byte[] getDocumentContent(Long documentId) {
                return amountText.getBytes(StandardCharsets.UTF_8);
            }
        };
    }

    private static ProcessExecutionService stubProcessService(final BigDecimal deductible) {
        return new ProcessExecutionService() {
            @Override
            public Object getProcessVariableLegacy(Long processId, String variableName) {
                return "policyDeductible".equals(variableName) ? deductible : null;
            }

            @Override
            public Object getProcessVariable(Long processId, String variableName) {
                return "policyDeductible".equals(variableName) ? deductible : null;
            }
        };
    }

    private static void assertEquals(Object expected, Object actual, String message) {
        if (!expected.equals(actual)) {
            throw new AssertionError(message + " | expected=" + expected + " actual=" + actual);
        }
    }

    public static void main(String[] args) throws Exception {
        // Test 1: Standard payout minus deductible
        CalculatePayoutSmartService svc = new CalculatePayoutSmartService(
                stubContentService("1500.00"),
                stubProcessService(new BigDecimal("250.00"))
        );
        svc.setClaimDocumentId(101L);
        svc.setProcessId(5001L);
        svc.run();
        assertEquals(new BigDecimal("1250.00"), svc.getNetPayoutAmount(), "Net payout calculation failed");
        if (svc.getAuditToken() == null || svc.getAuditToken().isEmpty()) {
            throw new AssertionError("Audit token should not be empty");
        }

        // Test 2: Deductible exceeds gross amount -> clamped to 0
        CalculatePayoutSmartService clamped = new CalculatePayoutSmartService(
                stubContentService("100.00"),
                stubProcessService(new BigDecimal("250.00"))
        );
        clamped.setClaimDocumentId(102L);
        clamped.setProcessId(5002L);
        clamped.run();
        assertEquals(BigDecimal.ZERO, clamped.getNetPayoutAmount(), "Clamped payout should be 0");

        System.out.println("PASS: CalculatePayoutSmartServiceTest (2/2 tests passed)");
    }
}
