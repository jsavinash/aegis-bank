plugins { id("com.aegis.buildlogic.spring-boot-application") }
application { mainClass.set("com.aegis.gateway.GatewayApplication") }
dependencies {
  implementation("org.springframework.boot:spring-boot-starter-actuator")
}