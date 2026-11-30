plugins { id("com.aegis.buildlogic.spring-boot-application") }
application { mainClass.set("com.aegis.notifications.NotificationsApplication") }
dependencies { implementation("org.springframework.boot:spring-boot-starter-validation") }
