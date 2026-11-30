plugins { id("com.aegis.buildlogic.spring-boot-application") }
application { mainClass.set("com.aegis.digitalassets.DigitalAssetsApplication") }
dependencies { implementation("org.springframework.boot:spring-boot-starter-validation") }
