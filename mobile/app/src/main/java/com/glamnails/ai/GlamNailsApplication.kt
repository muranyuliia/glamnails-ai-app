package com.glamnails.ai

import android.app.Application
import com.glamnails.ai.di.AppContainer

class GlamNailsApplication : Application() {

    lateinit var container: AppContainer
        private set

    override fun onCreate() {
        super.onCreate()
        container = AppContainer(this)
    }
}
