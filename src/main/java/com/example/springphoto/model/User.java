package com.example.springphoto.model;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.io.Serial;
import java.io.Serializable;

import lombok.Data;

@Entity
@Table(name = "users")
@Data
public class User implements Serializable {
    @Serial
    private static final long serialVersionUID = 1L;

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;
    
    private String username;
    private String email;
    private String displayName;
    private String preferredLanguage = "ja";
    private Integer expiryReminderDays = 3;
    private String dietaryPreference = "";
    private String allergies = "";
    private Integer servings = 2;
    private Integer maxCookingMinutes = 60;
    private String resetCodeHash;
    private java.time.LocalDateTime resetCodeExpiresAt;
    private String password;
    private boolean enabled;
}
