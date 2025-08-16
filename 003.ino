#include <WiFi.h>
#include <HTTPClient.h>

// WiFi credentials
const char* ssid = "Lettuce";
const char* password = "Tomatoes";

// Server details - Update this to your FastAPI server IP
const char* serverUrl = "http://litikodi-api.vercel.app/api";  // Change this IP to your computer's IP

void setup() {
    Serial.begin(115200);
    
    // Connect to WiFi
    WiFi.begin(ssid, password);
    Serial.print("Connecting to WiFi");
    
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }
    
    Serial.println();
    Serial.print("Connected to WiFi with IP: ");
    Serial.println(WiFi.localIP());
}

void loop() {
    // Check WiFi connection status
    if(WiFi.status() == WL_CONNECTED) {
        // Print WiFi signal strength
        int rssi = WiFi.RSSI();
        Serial.print("WiFi Signal Strength: ");
        Serial.print(rssi);
        Serial.println(" dBm");
        
        // Make HTTP GET request to check LED state
        HTTPClient http;
        
        // Configure the request
        http.begin(serverUrl);
        
        // Send GET request and get response code
        int httpResponseCode = http.GET();
        
        if(httpResponseCode > 0) {
            Serial.print("HTTP Response code: ");
            Serial.println(httpResponseCode);
            String payload = http.getString();
            Serial.println("Response payload:");
            Serial.println(payload);
        } else {
            Serial.print("Error code: ");
            Serial.println(httpResponseCode);
        }
        
        // Free resources
        http.end();
        
        // Wait before next request
        delay(1000);  // Check every second
    } else {
        Serial.println("WiFi disconnected, attempting to reconnect...");
        WiFi.begin(ssid, password);
        delay(1000);
    }
}
