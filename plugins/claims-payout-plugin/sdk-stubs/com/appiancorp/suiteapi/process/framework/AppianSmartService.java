package com.appiancorp.suiteapi.process.framework;

import com.appiancorp.suiteapi.common.exceptions.SmartServiceException;

public abstract class AppianSmartService {
    public abstract void run() throws SmartServiceException;
}
