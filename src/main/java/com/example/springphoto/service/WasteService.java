package com.example.springphoto.service;

import java.util.List;
import java.math.BigDecimal;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import com.example.springphoto.model.Food;
import com.example.springphoto.model.User;
import com.example.springphoto.model.WasteEvent;
import com.example.springphoto.repository.FoodRepository;
import com.example.springphoto.repository.WasteEventRepository;
import lombok.RequiredArgsConstructor;

@Service
@RequiredArgsConstructor
public class WasteService {
    private final FoodRepository foods;
    private final WasteEventRepository events;
    private final HouseholdService householdService;

    public List<WasteEvent> history(User user) { return events.findByUser_IdInOrderByRecordedAtDesc(householdService.accessibleUserIds(user)); }

    @Transactional
    public WasteEvent recordWaste(Long foodId, BigDecimal quantity, String reason, User user) {
        Food food = foods.findById(foodId).orElseThrow(() -> new IllegalArgumentException("Food not found"));
        if (!householdService.canAccess(food.getUser(), user))
            throw new SecurityException("Food does not belong to this account");
        BigDecimal wasted = quantity == null ? food.getQuantity() : quantity;
        if (wasted == null || wasted.compareTo(BigDecimal.ZERO) <= 0 || wasted.compareTo(food.getQuantity()) > 0) throw new IllegalArgumentException("Waste quantity must be greater than zero and no more than current stock");
        if (wasted.scale() > 3 || wasted.precision() > 10) throw new IllegalArgumentException("Use up to three decimal places");
        WasteEvent event = new WasteEvent();
        event.setFoodName(food.getName()); event.setCategory(food.getCategory()); event.setQuantity(wasted); event.setUnit(food.getUnit() == null ? "piece" : food.getUnit());
        event.setReason(reason == null || reason.isBlank() ? "Other" : reason.trim()); event.setUser(user);
        BigDecimal remaining = food.getQuantity().subtract(wasted);
        if (remaining.compareTo(BigDecimal.ZERO) == 0) foods.delete(food);
        else { food.setQuantity(remaining); foods.save(food); }
        return events.save(event);
    }
}
