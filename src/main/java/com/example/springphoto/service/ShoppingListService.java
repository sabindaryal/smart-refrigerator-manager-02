package com.example.springphoto.service;

import java.math.BigDecimal;
import java.util.List;
import org.springframework.stereotype.Service;
import com.example.springphoto.model.ShoppingItem;
import com.example.springphoto.model.User;
import com.example.springphoto.repository.ShoppingItemRepository;
import lombok.RequiredArgsConstructor;

@Service @RequiredArgsConstructor
public class ShoppingListService {
    private final ShoppingItemRepository repository;
    private final HouseholdService householdService;
    public List<ShoppingItem> list(User user) { return repository.findByUser_IdInOrderByPurchasedAscIdDesc(householdService.accessibleUserIds(user)); }
    public ShoppingItem add(String name, BigDecimal quantity, String unit, User user) {
        if (name == null || name.isBlank() || name.trim().length() > 80) throw new IllegalArgumentException("Enter an item name (up to 80 characters).");
        if (quantity == null || quantity.signum() <= 0 || quantity.scale() > 3 || quantity.precision() > 10) throw new IllegalArgumentException("Enter a positive amount with up to three decimal places.");
        ShoppingItem item = new ShoppingItem(); item.setName(name.trim()); item.setQuantity(quantity); item.setUnit(unit == null || unit.isBlank() ? "piece" : unit); item.setUser(user);
        return repository.save(item);
    }
    public ShoppingItem toggle(Long id, boolean purchased, User user) {
        ShoppingItem item = owned(id, user); item.setPurchased(purchased); return repository.save(item);
    }
    public void delete(Long id, User user) { repository.delete(owned(id, user)); }
    private ShoppingItem owned(Long id, User user) {
        ShoppingItem item = repository.findById(id).orElseThrow(() -> new IllegalArgumentException("Shopping item not found."));
        if (!householdService.canAccess(item.getUser(), user)) throw new SecurityException("Shopping item does not belong to this account.");
        return item;
    }
}
