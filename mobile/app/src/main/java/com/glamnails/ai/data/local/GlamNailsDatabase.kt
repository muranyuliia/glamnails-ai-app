package com.glamnails.ai.data.local

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

@Database(entities = [HistoryEntity::class], version = 1, exportSchema = false)
abstract class GlamNailsDatabase : RoomDatabase() {

    abstract fun historyDao(): HistoryDao

    companion object {
        private const val DB_NAME = "glamnails.db"

        @Volatile
        private var instance: GlamNailsDatabase? = null

        fun get(context: Context): GlamNailsDatabase =
            instance ?: synchronized(this) {
                instance ?: Room.databaseBuilder(
                    context.applicationContext,
                    GlamNailsDatabase::class.java,
                    DB_NAME
                ).build().also { instance = it }
            }
    }
}
