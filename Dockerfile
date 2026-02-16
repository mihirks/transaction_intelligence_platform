# Use official OpenJDK 21 image
FROM eclipse-temurin:21-jdk-alpine

# Set work directory
WORKDIR /app

# Copy Maven wrapper and pom
COPY mvnw .
COPY .mvn .mvn
COPY pom.xml .

# Copy source code
COPY src src

# Make Maven wrapper executable
RUN chmod +x mvnw

# Build the project
RUN ./mvnw clean package -DskipTests

# Expose port
EXPOSE 8080
ENV SPRING_REDIS_HOST=redis
ENV SPRING_REDIS_PORT=6379

# Run the jar
CMD ["java", "-jar", "target/transaction_intelligence_platform-0.0.1-SNAPSHOT.jar"]
