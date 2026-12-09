package com.appiancorp.suiteapi.common.exceptions;

public class SmartServiceException extends Exception {
    public SmartServiceException(String message) {
        super(message);
    }

    public SmartServiceException(String message, Throwable cause) {
        super(message, cause);
    }
}
