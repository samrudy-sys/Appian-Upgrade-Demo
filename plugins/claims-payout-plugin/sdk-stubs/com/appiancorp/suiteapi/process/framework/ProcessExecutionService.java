package com.appiancorp.suiteapi.process.framework;

public interface ProcessExecutionService {
    /**
     * @deprecated Removed in Appian 25.1. Use {@link #getProcessVariable(Long, String)} instead.
     */
    @Deprecated(forRemoval = true, since = "24.1")
    Object getProcessVariableLegacy(Long processId, String variableName);

    /**
     * Appian 25.1 supported API for reading typed process variables.
     */
    Object getProcessVariable(Long processId, String variableName);
}
