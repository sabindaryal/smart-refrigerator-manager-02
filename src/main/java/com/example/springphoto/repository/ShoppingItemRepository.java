package com.example.springphoto.repository;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import com.example.springphoto.model.ShoppingItem;
import com.example.springphoto.model.User;

public interface ShoppingItemRepository extends JpaRepository<ShoppingItem, Long> {
    List<ShoppingItem> findByUserOrderByPurchasedAscIdDesc(User user);
    List<ShoppingItem> findByUser_IdInOrderByPurchasedAscIdDesc(java.util.Collection<Integer> userIds);
}
