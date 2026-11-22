package com.example.springphoto.service;

import java.time.LocalDate;
import java.math.BigDecimal;
import java.util.Set;
import java.util.List;

import org.springframework.stereotype.Service;

import com.example.springphoto.model.Food;
import com.example.springphoto.model.User;
import com.example.springphoto.repository.FoodRepository;
import lombok.RequiredArgsConstructor;

@Service
@RequiredArgsConstructor
public class FoodService {
	private final FoodRepository foodRepository;
	private final HouseholdService householdService;
	private static final Set<String> UNITS = Set.of("piece", "pack", "loaf", "kg", "g", "l", "ml", "portion", "bottle", "carton", "bag");
	private static final Set<String> STORAGE_TYPES = Set.of("fresh", "cooked");

	public List<Food> getAllFoods(User user) {
		return foodRepository.findByUser_IdInOrderByIdAsc(householdService.accessibleUserIds(user));
	}

	public void saveFood(Food food, User user) {
		food.setUser(user);
		if (food.getQuantity() == null || food.getQuantity().compareTo(BigDecimal.ZERO) <= 0) {
			throw new IllegalArgumentException("Quantity must be greater than zero");
		}
		validatePrecision(food.getQuantity());
		food.setUnit(normalizeChoice(food.getUnit(), "piece", UNITS, "unit"));
		food.setStorageType(normalizeChoice(food.getStorageType(), "fresh", STORAGE_TYPES, "storage type"));

		if (food.getNeedsRestock() == null)
			food.setNeedsRestock(false);
		foodRepository.save(food);
	}

	public Food updateFoodStatus(Long id, BigDecimal quantity, String unit, String storageType, Boolean needsRestock, LocalDate expiryDate, User user) {
		Food food = foodRepository.findById(id)
				.orElseThrow(() -> new RuntimeException("Food not found"));

		if (!householdService.canAccess(food.getUser(), user)) {
			throw new RuntimeException("権限がありません");
		}

		if (quantity != null) {
			if (quantity.compareTo(BigDecimal.ZERO) < 0) {
				throw new IllegalArgumentException("Quantity cannot be negative");
			}
			validatePrecision(quantity);
			food.setQuantity(quantity);
		}
		if (unit != null || food.getUnit() == null) food.setUnit(normalizeChoice(unit, "piece", UNITS, "unit"));
		if (storageType != null || food.getStorageType() == null) food.setStorageType(normalizeChoice(storageType, "fresh", STORAGE_TYPES, "storage type"));

		if (needsRestock != null) {
			food.setNeedsRestock(needsRestock);
		}

		if (expiryDate != null) {
			food.setExpiryDate(expiryDate);
		}

		return foodRepository.save(food);
	}

	public void consumeFood(Long id, BigDecimal amount, User user) {
		Food food = foodRepository.findById(id).orElseThrow(() -> new RuntimeException("Food not found"));
		if (!householdService.canAccess(food.getUser(), user)) {
			throw new SecurityException("Food does not belong to this account");
		}
		if (amount == null || amount.compareTo(BigDecimal.ZERO) <= 0 || amount.compareTo(food.getQuantity()) > 0) {
			throw new IllegalArgumentException("Amount must be greater than zero and no more than current stock");
		}
		validatePrecision(amount);
		BigDecimal remaining = food.getQuantity().subtract(amount);
		if (remaining.compareTo(BigDecimal.ZERO) == 0) foodRepository.delete(food);
		else {
			food.setQuantity(remaining);
			foodRepository.save(food);
		}
	}

	private String normalizeChoice(String value, String fallback, Set<String> allowed, String label) {
		String normalized = value == null || value.isBlank() ? fallback : value.trim().toLowerCase(java.util.Locale.ROOT);
		if (!allowed.contains(normalized)) throw new IllegalArgumentException("Unsupported " + label);
		return normalized;
	}

	private void validatePrecision(BigDecimal value) {
		if (value.scale() > 3 || value.precision() > 10) throw new IllegalArgumentException("Use up to three decimal places");
	}

	public void deleteFood(Long id, User user) {
		Food food = foodRepository.findById(id)
				.orElseThrow(() -> new RuntimeException("Food not found"));
		if (!householdService.canAccess(food.getUser(), user)) {
			throw new RuntimeException("他人の食材は削除できません");
		}
		foodRepository.deleteById(id);
	}
}
