package com.example.springphoto.model;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.math.BigDecimal;

import jakarta.persistence.Entity;
import jakarta.persistence.Column;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Digits;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import com.fasterxml.jackson.annotation.JsonIgnore;

import lombok.Data;

@Entity
@Table(name = "foods")
@Data
public class Food {
	@Id
	@GeneratedValue(strategy = GenerationType.IDENTITY)
	private Long id;

	@NotBlank(message = "食材名は必須です")
	@Size(max = 50, message = "食材名は50文字以内で入力してください")
	private String name;

	@NotNull(message = "期限は必須です")
	private LocalDate expiryDate;

	private String category;

	@NotNull(message = "Quantity is required")
	@DecimalMin(value = "0.0", message = "Quantity cannot be negative")
	@Digits(integer = 7, fraction = 3, message = "Use up to three decimal places")
	@Column(precision = 10, scale = 3)
	private BigDecimal quantity;

	private String unit = "piece";

	private String storageType = "fresh";

	private Boolean needsRestock = false;

	@ManyToOne(fetch = FetchType.LAZY)
	@JoinColumn(name = "user_id")
	@JsonIgnore
	private User user;

	private Long getDaysUntilExpiry() {
		if (this.expiryDate == null)
			return null;
		return ChronoUnit.DAYS.between(LocalDate.now(), this.expiryDate);
	}

	public String getStatus() {
		Long diffDays = getDaysUntilExpiry();
		if (diffDays == null)
			return "safe";
		if (diffDays <= 0)
			return "danger";
		if (diffDays <= 3)
			return "warning";

		return "safe";
	}

	public String getStatusMessage() {
		if (this.quantity != null && this.quantity.compareTo(BigDecimal.ZERO) <= 0)
			return "在庫がなくなりました！";

		Long diffDays = getDaysUntilExpiry();
		if (diffDays == null)
			return "";
		if (diffDays <= 0)
			return "期限切れ！急いで！";
		if (diffDays <= 3)
			return "そろそろ危ない（あと" + diffDays + "日以内）";

		return "あと " + diffDays + " 日";
	}
}
