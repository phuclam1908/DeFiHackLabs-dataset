// File: @openzeppelin/contracts/utils/Context.sol
// SPDX-License-Identifier: MIT
// OpenZeppelin Contracts (last updated v5.0.1) (utils/Context.sol)

pragma solidity ^0.8.20;

/**
 * @dev Provides information about the current execution context, including the
 * sender of the transaction and its data. While these are generally available
 * via msg.sender and msg.data, they should not be accessed in such a direct
 * manner, since when dealing with meta-transactions the account sending and
 * paying for execution may not be the actual sender (as far as an application
 * is concerned).
 *
 * This contract is only required for intermediate, library-like contracts.
 */
abstract contract Context {
    function _msgSender() internal view virtual returns (address) {
        return msg.sender;
    }

    function _msgData() internal view virtual returns (bytes calldata) {
        return msg.data;
    }

    function _contextSuffixLength() internal view virtual returns (uint256) {
        return 0;
    }
}

// File: @openzeppelin/contracts/access/Ownable.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.0.0) (access/Ownable.sol)

pragma solidity ^0.8.20;



/**
 * @dev Contract module which provides a basic access control mechanism, where
 * there is an account (an owner) that can be granted exclusive access to
 * specific functions.
 *
 * The initial owner is set to the address provided by the deployer. This can
 * later be changed with {transferOwnership}.
 *
 * This module is used through inheritance. It will make available the modifier
 * `onlyOwner`, which can be applied to your functions to restrict their use to
 * the owner.
 */
abstract contract Ownable is Context {
    address private _owner;

    /**
     * @dev The caller account is not authorized to perform an operation.
     */
    error OwnableUnauthorizedAccount(address account);

    /**
     * @dev The owner is not a valid owner account. (eg. `address(0)`)
     */
    error OwnableInvalidOwner(address owner);

    event OwnershipTransferred(address indexed previousOwner, address indexed newOwner);

    /**
     * @dev Initializes the contract setting the address provided by the deployer as the initial owner.
     */
    constructor(address initialOwner) {
        if (initialOwner == address(0)) {
            revert OwnableInvalidOwner(address(0));
        }
        _transferOwnership(initialOwner);
    }

    /**
     * @dev Throws if called by any account other than the owner.
     */
    modifier onlyOwner() {
        _checkOwner();
        _;
    }

    /**
     * @dev Returns the address of the current owner.
     */
    function owner() public view virtual returns (address) {
        return _owner;
    }

    /**
     * @dev Throws if the sender is not the owner.
     */
    function _checkOwner() internal view virtual {
        if (owner() != _msgSender()) {
            revert OwnableUnauthorizedAccount(_msgSender());
        }
    }

    /**
     * @dev Leaves the contract without owner. It will not be possible to call
     * `onlyOwner` functions. Can only be called by the current owner.
     *
     * NOTE: Renouncing ownership will leave the contract without an owner,
     * thereby disabling any functionality that is only available to the owner.
     */
    function renounceOwnership() public virtual onlyOwner {
        _transferOwnership(address(0));
    }

    /**
     * @dev Transfers ownership of the contract to a new account (`newOwner`).
     * Can only be called by the current owner.
     */
    function transferOwnership(address newOwner) public virtual onlyOwner {
        if (newOwner == address(0)) {
            revert OwnableInvalidOwner(address(0));
        }
        _transferOwnership(newOwner);
    }

    /**
     * @dev Transfers ownership of the contract to a new account (`newOwner`).
     * Internal function without access restriction.
     */
    function _transferOwnership(address newOwner) internal virtual {
        address oldOwner = _owner;
        _owner = newOwner;
        emit OwnershipTransferred(oldOwner, newOwner);
    }
}

// File: @openzeppelin/contracts/token/ERC20/IERC20.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (token/ERC20/IERC20.sol)

pragma solidity >=0.4.16;

/**
 * @dev Interface of the ERC-20 standard as defined in the ERC.
 */
interface IERC20 {
    /**
     * @dev Emitted when `value` tokens are moved from one account (`from`) to
     * another (`to`).
     *
     * Note that `value` may be zero.
     */
    event Transfer(address indexed from, address indexed to, uint256 value);

    /**
     * @dev Emitted when the allowance of a `spender` for an `owner` is set by
     * a call to {approve}. `value` is the new allowance.
     */
    event Approval(address indexed owner, address indexed spender, uint256 value);

    /**
     * @dev Returns the value of tokens in existence.
     */
    function totalSupply() external view returns (uint256);

    /**
     * @dev Returns the value of tokens owned by `account`.
     */
    function balanceOf(address account) external view returns (uint256);

    /**
     * @dev Moves a `value` amount of tokens from the caller's account to `to`.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * Emits a {Transfer} event.
     */
    function transfer(address to, uint256 value) external returns (bool);

    /**
     * @dev Returns the remaining number of tokens that `spender` will be
     * allowed to spend on behalf of `owner` through {transferFrom}. This is
     * zero by default.
     *
     * This value changes when {approve} or {transferFrom} are called.
     */
    function allowance(address owner, address spender) external view returns (uint256);

    /**
     * @dev Sets a `value` amount of tokens as the allowance of `spender` over the
     * caller's tokens.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * IMPORTANT: Beware that changing an allowance with this method brings the risk
     * that someone may use both the old and the new allowance by unfortunate
     * transaction ordering. One possible solution to mitigate this race
     * condition is to first reduce the spender's allowance to 0 and set the
     * desired value afterwards:
     * https://github.com/ethereum/EIPs/issues/20#issuecomment-263524729
     *
     * Emits an {Approval} event.
     */
    function approve(address spender, uint256 value) external returns (bool);

    /**
     * @dev Moves a `value` amount of tokens from `from` to `to` using the
     * allowance mechanism. `value` is then deducted from the caller's
     * allowance.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * Emits a {Transfer} event.
     */
    function transferFrom(address from, address to, uint256 value) external returns (bool);
}

// File: @openzeppelin/contracts/interfaces/IERC20.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (interfaces/IERC20.sol)

pragma solidity >=0.4.16;



// File: @openzeppelin/contracts/utils/introspection/IERC165.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (utils/introspection/IERC165.sol)

pragma solidity >=0.4.16;

/**
 * @dev Interface of the ERC-165 standard, as defined in the
 * https://eips.ethereum.org/EIPS/eip-165[ERC].
 *
 * Implementers can declare support of contract interfaces, which can then be
 * queried by others ({ERC165Checker}).
 *
 * For an implementation, see {ERC165}.
 */
interface IERC165 {
    /**
     * @dev Returns true if this contract implements the interface defined by
     * `interfaceId`. See the corresponding
     * https://eips.ethereum.org/EIPS/eip-165#how-interfaces-are-identified[ERC section]
     * to learn more about how these ids are created.
     *
     * This function call must use less than 30 000 gas.
     */
    function supportsInterface(bytes4 interfaceId) external view returns (bool);
}

// File: @openzeppelin/contracts/interfaces/IERC165.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (interfaces/IERC165.sol)

pragma solidity >=0.4.16;



// File: @openzeppelin/contracts/interfaces/IERC1363.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (interfaces/IERC1363.sol)

pragma solidity >=0.6.2;




/**
 * @title IERC1363
 * @dev Interface of the ERC-1363 standard as defined in the https://eips.ethereum.org/EIPS/eip-1363[ERC-1363].
 *
 * Defines an extension interface for ERC-20 tokens that supports executing code on a recipient contract
 * after `transfer` or `transferFrom`, or code on a spender contract after `approve`, in a single transaction.
 */
interface IERC1363 is IERC20, IERC165 {
    /*
     * Note: the ERC-165 identifier for this interface is 0xb0202a11.
     * 0xb0202a11 ===
     *   bytes4(keccak256('transferAndCall(address,uint256)')) ^
     *   bytes4(keccak256('transferAndCall(address,uint256,bytes)')) ^
     *   bytes4(keccak256('transferFromAndCall(address,address,uint256)')) ^
     *   bytes4(keccak256('transferFromAndCall(address,address,uint256,bytes)')) ^
     *   bytes4(keccak256('approveAndCall(address,uint256)')) ^
     *   bytes4(keccak256('approveAndCall(address,uint256,bytes)'))
     */

    /**
     * @dev Moves a `value` amount of tokens from the caller's account to `to`
     * and then calls {IERC1363Receiver-onTransferReceived} on `to`.
     * @param to The address which you want to transfer to.
     * @param value The amount of tokens to be transferred.
     * @return A boolean value indicating whether the operation succeeded unless throwing.
     */
    function transferAndCall(address to, uint256 value) external returns (bool);

    /**
     * @dev Moves a `value` amount of tokens from the caller's account to `to`
     * and then calls {IERC1363Receiver-onTransferReceived} on `to`.
     * @param to The address which you want to transfer to.
     * @param value The amount of tokens to be transferred.
     * @param data Additional data with no specified format, sent in call to `to`.
     * @return A boolean value indicating whether the operation succeeded unless throwing.
     */
    function transferAndCall(address to, uint256 value, bytes calldata data) external returns (bool);

    /**
     * @dev Moves a `value` amount of tokens from `from` to `to` using the allowance mechanism
     * and then calls {IERC1363Receiver-onTransferReceived} on `to`.
     * @param from The address which you want to send tokens from.
     * @param to The address which you want to transfer to.
     * @param value The amount of tokens to be transferred.
     * @return A boolean value indicating whether the operation succeeded unless throwing.
     */
    function transferFromAndCall(address from, address to, uint256 value) external returns (bool);

    /**
     * @dev Moves a `value` amount of tokens from `from` to `to` using the allowance mechanism
     * and then calls {IERC1363Receiver-onTransferReceived} on `to`.
     * @param from The address which you want to send tokens from.
     * @param to The address which you want to transfer to.
     * @param value The amount of tokens to be transferred.
     * @param data Additional data with no specified format, sent in call to `to`.
     * @return A boolean value indicating whether the operation succeeded unless throwing.
     */
    function transferFromAndCall(address from, address to, uint256 value, bytes calldata data) external returns (bool);

    /**
     * @dev Sets a `value` amount of tokens as the allowance of `spender` over the
     * caller's tokens and then calls {IERC1363Spender-onApprovalReceived} on `spender`.
     * @param spender The address which will spend the funds.
     * @param value The amount of tokens to be spent.
     * @return A boolean value indicating whether the operation succeeded unless throwing.
     */
    function approveAndCall(address spender, uint256 value) external returns (bool);

    /**
     * @dev Sets a `value` amount of tokens as the allowance of `spender` over the
     * caller's tokens and then calls {IERC1363Spender-onApprovalReceived} on `spender`.
     * @param spender The address which will spend the funds.
     * @param value The amount of tokens to be spent.
     * @param data Additional data with no specified format, sent in call to `spender`.
     * @return A boolean value indicating whether the operation succeeded unless throwing.
     */
    function approveAndCall(address spender, uint256 value, bytes calldata data) external returns (bool);
}

// File: @openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.5.0) (token/ERC20/utils/SafeERC20.sol)

pragma solidity ^0.8.20;




/**
 * @title SafeERC20
 * @dev Wrappers around ERC-20 operations that throw on failure (when the token
 * contract returns false). Tokens that return no value (and instead revert or
 * throw on failure) are also supported, non-reverting calls are assumed to be
 * successful.
 * To use this library you can add a `using SafeERC20 for IERC20;` statement to your contract,
 * which allows you to call the safe operations as `token.safeTransfer(...)`, etc.
 */
library SafeERC20 {
    /**
     * @dev An operation with an ERC-20 token failed.
     */
    error SafeERC20FailedOperation(address token);

    /**
     * @dev Indicates a failed `decreaseAllowance` request.
     */
    error SafeERC20FailedDecreaseAllowance(address spender, uint256 currentAllowance, uint256 requestedDecrease);

    /**
     * @dev Transfer `value` amount of `token` from the calling contract to `to`. If `token` returns no value,
     * non-reverting calls are assumed to be successful.
     */
    function safeTransfer(IERC20 token, address to, uint256 value) internal {
        if (!_safeTransfer(token, to, value, true)) {
            revert SafeERC20FailedOperation(address(token));
        }
    }

    /**
     * @dev Transfer `value` amount of `token` from `from` to `to`, spending the approval given by `from` to the
     * calling contract. If `token` returns no value, non-reverting calls are assumed to be successful.
     */
    function safeTransferFrom(IERC20 token, address from, address to, uint256 value) internal {
        if (!_safeTransferFrom(token, from, to, value, true)) {
            revert SafeERC20FailedOperation(address(token));
        }
    }

    /**
     * @dev Variant of {safeTransfer} that returns a bool instead of reverting if the operation is not successful.
     */
    function trySafeTransfer(IERC20 token, address to, uint256 value) internal returns (bool) {
        return _safeTransfer(token, to, value, false);
    }

    /**
     * @dev Variant of {safeTransferFrom} that returns a bool instead of reverting if the operation is not successful.
     */
    function trySafeTransferFrom(IERC20 token, address from, address to, uint256 value) internal returns (bool) {
        return _safeTransferFrom(token, from, to, value, false);
    }

    /**
     * @dev Increase the calling contract's allowance toward `spender` by `value`. If `token` returns no value,
     * non-reverting calls are assumed to be successful.
     *
     * IMPORTANT: If the token implements ERC-7674 (ERC-20 with temporary allowance), and if the "client"
     * smart contract uses ERC-7674 to set temporary allowances, then the "client" smart contract should avoid using
     * this function. Performing a {safeIncreaseAllowance} or {safeDecreaseAllowance} operation on a token contract
     * that has a non-zero temporary allowance (for that particular owner-spender) will result in unexpected behavior.
     */
    function safeIncreaseAllowance(IERC20 token, address spender, uint256 value) internal {
        uint256 oldAllowance = token.allowance(address(this), spender);
        forceApprove(token, spender, oldAllowance + value);
    }

    /**
     * @dev Decrease the calling contract's allowance toward `spender` by `requestedDecrease`. If `token` returns no
     * value, non-reverting calls are assumed to be successful.
     *
     * IMPORTANT: If the token implements ERC-7674 (ERC-20 with temporary allowance), and if the "client"
     * smart contract uses ERC-7674 to set temporary allowances, then the "client" smart contract should avoid using
     * this function. Performing a {safeIncreaseAllowance} or {safeDecreaseAllowance} operation on a token contract
     * that has a non-zero temporary allowance (for that particular owner-spender) will result in unexpected behavior.
     */
    function safeDecreaseAllowance(IERC20 token, address spender, uint256 requestedDecrease) internal {
        unchecked {
            uint256 currentAllowance = token.allowance(address(this), spender);
            if (currentAllowance < requestedDecrease) {
                revert SafeERC20FailedDecreaseAllowance(spender, currentAllowance, requestedDecrease);
            }
            forceApprove(token, spender, currentAllowance - requestedDecrease);
        }
    }

    /**
     * @dev Set the calling contract's allowance toward `spender` to `value`. If `token` returns no value,
     * non-reverting calls are assumed to be successful. Meant to be used with tokens that require the approval
     * to be set to zero before setting it to a non-zero value, such as USDT.
     *
     * NOTE: If the token implements ERC-7674, this function will not modify any temporary allowance. This function
     * only sets the "standard" allowance. Any temporary allowance will remain active, in addition to the value being
     * set here.
     */
    function forceApprove(IERC20 token, address spender, uint256 value) internal {
        if (!_safeApprove(token, spender, value, false)) {
            if (!_safeApprove(token, spender, 0, true)) revert SafeERC20FailedOperation(address(token));
            if (!_safeApprove(token, spender, value, true)) revert SafeERC20FailedOperation(address(token));
        }
    }

    /**
     * @dev Performs an {ERC1363} transferAndCall, with a fallback to the simple {ERC20} transfer if the target has no
     * code. This can be used to implement an {ERC721}-like safe transfer that relies on {ERC1363} checks when
     * targeting contracts.
     *
     * Reverts if the returned value is other than `true`.
     */
    function transferAndCallRelaxed(IERC1363 token, address to, uint256 value, bytes memory data) internal {
        if (to.code.length == 0) {
            safeTransfer(token, to, value);
        } else if (!token.transferAndCall(to, value, data)) {
            revert SafeERC20FailedOperation(address(token));
        }
    }

    /**
     * @dev Performs an {ERC1363} transferFromAndCall, with a fallback to the simple {ERC20} transferFrom if the target
     * has no code. This can be used to implement an {ERC721}-like safe transfer that relies on {ERC1363} checks when
     * targeting contracts.
     *
     * Reverts if the returned value is other than `true`.
     */
    function transferFromAndCallRelaxed(
        IERC1363 token,
        address from,
        address to,
        uint256 value,
        bytes memory data
    ) internal {
        if (to.code.length == 0) {
            safeTransferFrom(token, from, to, value);
        } else if (!token.transferFromAndCall(from, to, value, data)) {
            revert SafeERC20FailedOperation(address(token));
        }
    }

    /**
     * @dev Performs an {ERC1363} approveAndCall, with a fallback to the simple {ERC20} approve if the target has no
     * code. This can be used to implement an {ERC721}-like safe transfer that rely on {ERC1363} checks when
     * targeting contracts.
     *
     * NOTE: When the recipient address (`to`) has no code (i.e. is an EOA), this function behaves as {forceApprove}.
     * Oppositely, when the recipient address (`to`) has code, this function only attempts to call {ERC1363-approveAndCall}
     * once without retrying, and relies on the returned value to be true.
     *
     * Reverts if the returned value is other than `true`.
     */
    function approveAndCallRelaxed(IERC1363 token, address to, uint256 value, bytes memory data) internal {
        if (to.code.length == 0) {
            forceApprove(token, to, value);
        } else if (!token.approveAndCall(to, value, data)) {
            revert SafeERC20FailedOperation(address(token));
        }
    }

    /**
     * @dev Imitates a Solidity `token.transfer(to, value)` call, relaxing the requirement on the return value: the
     * return value is optional (but if data is returned, it must not be false).
     *
     * @param token The token targeted by the call.
     * @param to The recipient of the tokens
     * @param value The amount of token to transfer
     * @param bubble Behavior switch if the transfer call reverts: bubble the revert reason or return a false boolean.
     */
    function _safeTransfer(IERC20 token, address to, uint256 value, bool bubble) private returns (bool success) {
        bytes4 selector = IERC20.transfer.selector;

        assembly ("memory-safe") {
            let fmp := mload(0x40)
            mstore(0x00, selector)
            mstore(0x04, and(to, shr(96, not(0))))
            mstore(0x24, value)
            success := call(gas(), token, 0, 0x00, 0x44, 0x00, 0x20)
            // if call success and return is true, all is good.
            // otherwise (not success or return is not true), we need to perform further checks
            if iszero(and(success, eq(mload(0x00), 1))) {
                // if the call was a failure and bubble is enabled, bubble the error
                if and(iszero(success), bubble) {
                    returndatacopy(fmp, 0x00, returndatasize())
                    revert(fmp, returndatasize())
                }
                // if the return value is not true, then the call is only successful if:
                // - the token address has code
                // - the returndata is empty
                success := and(success, and(iszero(returndatasize()), gt(extcodesize(token), 0)))
            }
            mstore(0x40, fmp)
        }
    }

    /**
     * @dev Imitates a Solidity `token.transferFrom(from, to, value)` call, relaxing the requirement on the return
     * value: the return value is optional (but if data is returned, it must not be false).
     *
     * @param token The token targeted by the call.
     * @param from The sender of the tokens
     * @param to The recipient of the tokens
     * @param value The amount of token to transfer
     * @param bubble Behavior switch if the transfer call reverts: bubble the revert reason or return a false boolean.
     */
    function _safeTransferFrom(
        IERC20 token,
        address from,
        address to,
        uint256 value,
        bool bubble
    ) private returns (bool success) {
        bytes4 selector = IERC20.transferFrom.selector;

        assembly ("memory-safe") {
            let fmp := mload(0x40)
            mstore(0x00, selector)
            mstore(0x04, and(from, shr(96, not(0))))
            mstore(0x24, and(to, shr(96, not(0))))
            mstore(0x44, value)
            success := call(gas(), token, 0, 0x00, 0x64, 0x00, 0x20)
            // if call success and return is true, all is good.
            // otherwise (not success or return is not true), we need to perform further checks
            if iszero(and(success, eq(mload(0x00), 1))) {
                // if the call was a failure and bubble is enabled, bubble the error
                if and(iszero(success), bubble) {
                    returndatacopy(fmp, 0x00, returndatasize())
                    revert(fmp, returndatasize())
                }
                // if the return value is not true, then the call is only successful if:
                // - the token address has code
                // - the returndata is empty
                success := and(success, and(iszero(returndatasize()), gt(extcodesize(token), 0)))
            }
            mstore(0x40, fmp)
            mstore(0x60, 0)
        }
    }

    /**
     * @dev Imitates a Solidity `token.approve(spender, value)` call, relaxing the requirement on the return value:
     * the return value is optional (but if data is returned, it must not be false).
     *
     * @param token The token targeted by the call.
     * @param spender The spender of the tokens
     * @param value The amount of token to transfer
     * @param bubble Behavior switch if the transfer call reverts: bubble the revert reason or return a false boolean.
     */
    function _safeApprove(IERC20 token, address spender, uint256 value, bool bubble) private returns (bool success) {
        bytes4 selector = IERC20.approve.selector;

        assembly ("memory-safe") {
            let fmp := mload(0x40)
            mstore(0x00, selector)
            mstore(0x04, and(spender, shr(96, not(0))))
            mstore(0x24, value)
            success := call(gas(), token, 0, 0x00, 0x44, 0x00, 0x20)
            // if call success and return is true, all is good.
            // otherwise (not success or return is not true), we need to perform further checks
            if iszero(and(success, eq(mload(0x00), 1))) {
                // if the call was a failure and bubble is enabled, bubble the error
                if and(iszero(success), bubble) {
                    returndatacopy(fmp, 0x00, returndatasize())
                    revert(fmp, returndatasize())
                }
                // if the return value is not true, then the call is only successful if:
                // - the token address has code
                // - the returndata is empty
                success := and(success, and(iszero(returndatasize()), gt(extcodesize(token), 0)))
            }
            mstore(0x40, fmp)
        }
    }
}

// File: @openzeppelin/contracts/utils/StorageSlot.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.1.0) (utils/StorageSlot.sol)
// This file was procedurally generated from scripts/generate/templates/StorageSlot.js.

pragma solidity ^0.8.20;

/**
 * @dev Library for reading and writing primitive types to specific storage slots.
 *
 * Storage slots are often used to avoid storage conflict when dealing with upgradeable contracts.
 * This library helps with reading and writing to such slots without the need for inline assembly.
 *
 * The functions in this library return Slot structs that contain a `value` member that can be used to read or write.
 *
 * Example usage to set ERC-1967 implementation slot:
 * ```solidity
 * contract ERC1967 {
 *     // Define the slot. Alternatively, use the SlotDerivation library to derive the slot.
 *     bytes32 internal constant _IMPLEMENTATION_SLOT = 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc;
 *
 *     function _getImplementation() internal view returns (address) {
 *         return StorageSlot.getAddressSlot(_IMPLEMENTATION_SLOT).value;
 *     }
 *
 *     function _setImplementation(address newImplementation) internal {
 *         require(newImplementation.code.length > 0);
 *         StorageSlot.getAddressSlot(_IMPLEMENTATION_SLOT).value = newImplementation;
 *     }
 * }
 * ```
 *
 * TIP: Consider using this library along with {SlotDerivation}.
 */
library StorageSlot {
    struct AddressSlot {
        address value;
    }

    struct BooleanSlot {
        bool value;
    }

    struct Bytes32Slot {
        bytes32 value;
    }

    struct Uint256Slot {
        uint256 value;
    }

    struct Int256Slot {
        int256 value;
    }

    struct StringSlot {
        string value;
    }

    struct BytesSlot {
        bytes value;
    }

    /**
     * @dev Returns an `AddressSlot` with member `value` located at `slot`.
     */
    function getAddressSlot(bytes32 slot) internal pure returns (AddressSlot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns a `BooleanSlot` with member `value` located at `slot`.
     */
    function getBooleanSlot(bytes32 slot) internal pure returns (BooleanSlot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns a `Bytes32Slot` with member `value` located at `slot`.
     */
    function getBytes32Slot(bytes32 slot) internal pure returns (Bytes32Slot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns a `Uint256Slot` with member `value` located at `slot`.
     */
    function getUint256Slot(bytes32 slot) internal pure returns (Uint256Slot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns a `Int256Slot` with member `value` located at `slot`.
     */
    function getInt256Slot(bytes32 slot) internal pure returns (Int256Slot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns a `StringSlot` with member `value` located at `slot`.
     */
    function getStringSlot(bytes32 slot) internal pure returns (StringSlot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns an `StringSlot` representation of the string storage pointer `store`.
     */
    function getStringSlot(string storage store) internal pure returns (StringSlot storage r) {
        assembly ("memory-safe") {
            r.slot := store.slot
        }
    }

    /**
     * @dev Returns a `BytesSlot` with member `value` located at `slot`.
     */
    function getBytesSlot(bytes32 slot) internal pure returns (BytesSlot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns an `BytesSlot` representation of the bytes storage pointer `store`.
     */
    function getBytesSlot(bytes storage store) internal pure returns (BytesSlot storage r) {
        assembly ("memory-safe") {
            r.slot := store.slot
        }
    }
}

// File: @openzeppelin/contracts/utils/ReentrancyGuard.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.5.0) (utils/ReentrancyGuard.sol)

pragma solidity ^0.8.20;



/**
 * @dev Contract module that helps prevent reentrant calls to a function.
 *
 * Inheriting from `ReentrancyGuard` will make the {nonReentrant} modifier
 * available, which can be applied to functions to make sure there are no nested
 * (reentrant) calls to them.
 *
 * Note that because there is a single `nonReentrant` guard, functions marked as
 * `nonReentrant` may not call one another. This can be worked around by making
 * those functions `private`, and then adding `external` `nonReentrant` entry
 * points to them.
 *
 * TIP: If EIP-1153 (transient storage) is available on the chain you're deploying at,
 * consider using {ReentrancyGuardTransient} instead.
 *
 * TIP: If you would like to learn more about reentrancy and alternative ways
 * to protect against it, check out our blog post
 * https://blog.openzeppelin.com/reentrancy-after-istanbul/[Reentrancy After Istanbul].
 *
 * IMPORTANT: Deprecated. This storage-based reentrancy guard will be removed and replaced
 * by the {ReentrancyGuardTransient} variant in v6.0.
 *
 * @custom:stateless
 */
abstract contract ReentrancyGuard {
    using StorageSlot for bytes32;

    // keccak256(abi.encode(uint256(keccak256("openzeppelin.storage.ReentrancyGuard")) - 1)) & ~bytes32(uint256(0xff))
    bytes32 private constant REENTRANCY_GUARD_STORAGE =
        0x9b779b17422d0df92223018b32b4d1fa46e071723d6817e2486d003becc55f00;

    // Booleans are more expensive than uint256 or any type that takes up a full
    // word because each write operation emits an extra SLOAD to first read the
    // slot's contents, replace the bits taken up by the boolean, and then write
    // back. This is the compiler's defense against contract upgrades and
    // pointer aliasing, and it cannot be disabled.

    // The values being non-zero value makes deployment a bit more expensive,
    // but in exchange the refund on every call to nonReentrant will be lower in
    // amount. Since refunds are capped to a percentage of the total
    // transaction's gas, it is best to keep them low in cases like this one, to
    // increase the likelihood of the full refund coming into effect.
    uint256 private constant NOT_ENTERED = 1;
    uint256 private constant ENTERED = 2;

    /**
     * @dev Unauthorized reentrant call.
     */
    error ReentrancyGuardReentrantCall();

    constructor() {
        _reentrancyGuardStorageSlot().getUint256Slot().value = NOT_ENTERED;
    }

    /**
     * @dev Prevents a contract from calling itself, directly or indirectly.
     * Calling a `nonReentrant` function from another `nonReentrant`
     * function is not supported. It is possible to prevent this from happening
     * by making the `nonReentrant` function external, and making it call a
     * `private` function that does the actual work.
     */
    modifier nonReentrant() {
        _nonReentrantBefore();
        _;
        _nonReentrantAfter();
    }

    /**
     * @dev A `view` only version of {nonReentrant}. Use to block view functions
     * from being called, preventing reading from inconsistent contract state.
     *
     * CAUTION: This is a "view" modifier and does not change the reentrancy
     * status. Use it only on view functions. For payable or non-payable functions,
     * use the standard {nonReentrant} modifier instead.
     */
    modifier nonReentrantView() {
        _nonReentrantBeforeView();
        _;
    }

    function _nonReentrantBeforeView() private view {
        if (_reentrancyGuardEntered()) {
            revert ReentrancyGuardReentrantCall();
        }
    }

    function _nonReentrantBefore() private {
        // On the first call to nonReentrant, _status will be NOT_ENTERED
        _nonReentrantBeforeView();

        // Any calls to nonReentrant after this point will fail
        _reentrancyGuardStorageSlot().getUint256Slot().value = ENTERED;
    }

    function _nonReentrantAfter() private {
        // By storing the original value once again, a refund is triggered (see
        // https://eips.ethereum.org/EIPS/eip-2200)
        _reentrancyGuardStorageSlot().getUint256Slot().value = NOT_ENTERED;
    }

    /**
     * @dev Returns true if the reentrancy guard is currently set to "entered", which indicates there is a
     * `nonReentrant` function in the call stack.
     */
    function _reentrancyGuardEntered() internal view returns (bool) {
        return _reentrancyGuardStorageSlot().getUint256Slot().value == ENTERED;
    }

    function _reentrancyGuardStorageSlot() internal pure virtual returns (bytes32) {
        return REENTRANCY_GUARD_STORAGE;
    }
}

// File: TIP/1015/TIPMine.sol
// SPDX-License: MIT
pragma solidity ^0.8.17;






/**
 * @title TIP Mine - 爆块合约 + 节点/单币质押奖励
 * @notice 从 StakeCore 迁移以下功能以降低 bytecode：
 *   1. 爆块销毁 + 分配（原有）
 *   2. 节点 TIP 奖励池（distributeNodeReward / claimNodeReward）
 *   3. 单币质押（distributeSellFee / stakeTIP / unstakeTIP / claimStakeReward）
 *
 * 分配比例：LP 60%、节点15%、D等级14%、基金会5%、合伙人6%
 * 销毁率：80%→30% 递减 0.5%/天
 * 节点 TIP 分配权重：A=1, B=3, C=10（共14份）
 */

interface ITIPTokenMine {
    function burnFromPool(uint256 amount) external;
    function distributeFromPool(address to, uint256 amount) external;
    function poolBalance() external view returns (uint256);
}

interface ITIPCardMine {
    function cardCount(uint256 _type) external view returns (uint256);
    function userCardType(address _user) external view returns (uint256);
}

interface ITIPStakeCoreRead {
    function isBlacklisted(address _user) external view returns (bool);
}

contract TIPMine is Ownable, ReentrancyGuard {
    using SafeERC20 for IERC20;

    IERC20 public tipToken;
    address public stakeCore;
    address public tipCard;
    address public foundation;
    address public partner;
    address public adminContract;

    // ============ 爆块参数 ============
    uint256 public constant DAILY_RELEASE_RATE = 200; // 2%
    uint256 public constant MAX_BURN_RATE = 8000;     // 初始80%
    uint256 public constant MIN_BURN_RATE = 3000;     // 最低30%
    uint256 public constant BURN_DECAY_RATE = 50;     // 每天递减0.5%

    // ============ 分配比例 ============
    uint256 public lpRatio = 6000;       // LP 60%
    uint256 public nodeRatio = 1500;     // 节点 15%
    uint256 public dLevelRatio = 1400;   // D等级 14%
    uint256 public foundationRatio = 500;// 基金会 5%
    uint256 public partnerRatio = 600;   // 合伙人 6%

    // ============ 爆块状态 ============
    uint256 public lastMineTime;
    uint256 public totalMined;
    uint256 public totalBurned;
    uint256 public totalDistributed;
    uint256 public mineDays;
    uint256 public initialTotalSupply;

    // ============ 节点 TIP 奖励（从 StakeCore 迁入） ============
    uint256[3] public nA;  // 每卡累积器: 0=A, 1=B, 2=C
    mapping(address => uint256[3]) public userNftF;  // 用户 debt
    mapping(address => uint256) public totalNodeRewardClaimed;

    // ============ 单币质押（从 StakeCore 迁入） ============
    uint256[4] public sA;  // 奖励累积器
    uint256[4] public tS;  // 各池总质押量
    mapping(address => mapping(uint => uint256)) public sAmt;
    mapping(address => mapping(uint => uint256)) public sDebt;
    mapping(address => mapping(uint => uint256)) public sTime;
    uint256[4] public stakeDurations = [30 days, 90 days, 180 days, 360 days];
    uint256[4] public stakeWeights = [5, 10, 15, 20];

    // ============ 事件 ============
    event Mined(uint256 release, uint256 burn, uint256 distribute, uint256 burnRate, uint256 timestamp);
    event Distributed(address indexed to, uint256 amount, string category);
    event InitialSupplySet(uint256 supply);
    event NodeRewardClaimed(address indexed user, uint8 cardType, uint256 amount);
    event TIPStaked(address indexed user, uint8 pool, uint256 amount);
    event TIPUnstaked(address indexed user, uint8 pool, uint256 amount);
    event StakeRewardClaimed(address indexed user, uint8 pool, uint256 amount);
    event SellFeeDistributed(uint256 amount);

    modifier onlyOwnerOrAdmin() {
        require(msg.sender == owner() || msg.sender == adminContract, "!auth");
        _;
    }

    constructor() Ownable(msg.sender) {}

    // ============ 设置函数 ============
    function setAdminContract(address _admin) external onlyOwner { adminContract = _admin; }
    function setPartner(address _addr) external onlyOwnerOrAdmin { partner = _addr; }
    function setTipToken(address _tip) external onlyOwner { tipToken = IERC20(_tip); }
    function setTipCard(address _card) external onlyOwner { tipCard = _card; }
    function setFoundation(address _addr) external onlyOwnerOrAdmin { foundation = _addr; }

    function setInitialTotalSupply(uint256 _supply) external onlyOwnerOrAdmin {
        require(initialTotalSupply == 0, "set");
        initialTotalSupply = _supply;
        emit InitialSupplySet(_supply);
    }

    function setLastMineTime(uint256 _time) external onlyOwnerOrAdmin { lastMineTime = _time; }

    function setAddresses(address _stakeCore, address _foundation, address _partner) external onlyOwnerOrAdmin {
        stakeCore = _stakeCore;
        foundation = _foundation;
        partner = _partner;
    }

    function setRatios(uint256 _lp, uint256 _node, uint256 _dLevel, uint256 _foundation, uint256 _partner) external onlyOwnerOrAdmin {
        require(_lp + _node + _dLevel + _foundation + _partner == 10000, "!ratios");
        lpRatio = _lp; nodeRatio = _node; dLevelRatio = _dLevel; foundationRatio = _foundation; partnerRatio = _partner;
    }

    // ============ 爆块 ============
    function mine() external nonReentrant {
        require(initialTotalSupply > 0, "!supply");
        require(block.timestamp >= lastMineTime + 1 days, "too early");

        uint256 remaining = initialTotalSupply - totalMined;
        if (remaining == 0) { lastMineTime = block.timestamp; return; }

        uint256 releaseAmount = remaining * DAILY_RELEASE_RATE / 10000;
        if (releaseAmount == 0) { lastMineTime = block.timestamp; return; }
        if (releaseAmount > remaining) releaseAmount = remaining;

        uint256 burnRate = _getCurrentBurnRate();
        uint256 burnAmount = releaseAmount * burnRate / 10000;
        uint256 distributeAmount = releaseAmount - burnAmount;

        lastMineTime = block.timestamp;
        totalMined += releaseAmount;
        totalBurned += burnAmount;
        totalDistributed += distributeAmount;
        mineDays++;

        // 销毁
        if (burnAmount > 0) {
            (bool s, ) = address(tipToken).call(abi.encodeWithSignature("burnFromPool(uint256)", burnAmount));
            require(s, "burn failed");
        }

        // 分配
        uint256 lpAmt = distributeAmount * lpRatio / 10000;
        uint256 nodeAmt = distributeAmount * nodeRatio / 10000;
        uint256 dLevelAmt = distributeAmount * dLevelRatio / 10000;
        uint256 foundAmt = distributeAmount * foundationRatio / 10000;
        uint256 partnerAmt = distributeAmount - lpAmt - nodeAmt - dLevelAmt - foundAmt;

        // LP 奖励 → StakeCore（LP 管理仍在 StakeCore）
        if (lpAmt > 0) {
            (bool s1, ) = address(tipToken).call(abi.encodeWithSignature("distributeFromPool(address,uint256)", stakeCore, lpAmt));
            if (s1) _safeCall(stakeCore, abi.encodeWithSignature("distributeLPReward(uint256)", lpAmt));
            emit Distributed(stakeCore, lpAmt, "LP");
        }

        // 节点奖励 → Mine 自身（TIP 留在 Mine，用户从 Mine 领取）
        if (nodeAmt > 0) {
            (bool s1, ) = address(tipToken).call(abi.encodeWithSignature("distributeFromPool(address,uint256)", address(this), nodeAmt));
            if (s1) _distributeNodeReward(nodeAmt);
            emit Distributed(address(this), nodeAmt, "Node");
        }

        // D等级奖励 → StakeCore（D等级与用户关系紧密耦合，保留在 StakeCore）
        if (dLevelAmt > 0) {
            (bool s1, ) = address(tipToken).call(abi.encodeWithSignature("distributeFromPool(address,uint256)", stakeCore, dLevelAmt));
            if (s1) _safeCall(stakeCore, abi.encodeWithSignature("distributeDRankReward(uint256)", dLevelAmt));
            emit Distributed(stakeCore, dLevelAmt, "DLevel");
        }

        // 基金会
        if (foundAmt > 0 && foundation != address(0)) {
            _safeCall(address(tipToken), abi.encodeWithSignature("distributeFromPool(address,uint256)", foundation, foundAmt));
            emit Distributed(foundation, foundAmt, "Foundation");
        }

        // 合伙人
        if (partnerAmt > 0 && partner != address(0)) {
            _safeCall(address(tipToken), abi.encodeWithSignature("distributeFromPool(address,uint256)", partner, partnerAmt));
            emit Distributed(partner, partnerAmt, "Partner");
        }

        emit Mined(releaseAmount, burnAmount, distributeAmount, burnRate, block.timestamp);
    }

    function _safeCall(address target, bytes memory data) internal returns (bool) {
        (bool success, ) = target.call(data);
        return success;
    }

    function _getCurrentBurnRate() internal view returns (uint256) {
        uint256 rate = MAX_BURN_RATE - (mineDays * BURN_DECAY_RATE);
        return rate < MIN_BURN_RATE ? MIN_BURN_RATE : rate;
    }

    function getNextMineInfo() external view returns (
        uint256 nextMineTime, uint256 burnRate, uint256 estRelease, uint256 estBurn, uint256 estDistribute
    ) {
        nextMineTime = lastMineTime + 1 days;
        burnRate = _getCurrentBurnRate();
        uint256 remaining = initialTotalSupply - totalMined;
        estRelease = remaining * DAILY_RELEASE_RATE / 10000;
        estBurn = estRelease * burnRate / 10000;
        estDistribute = estRelease - estBurn;
    }

    // ============ 节点 TIP 奖励（从 StakeCore 迁入） ============

    function _distributeNodeReward(uint256 _amount) internal {
        require(tipCard != address(0), "!card");
        uint256 cntA = ITIPCardMine(tipCard).cardCount(0);
        uint256 cntB = ITIPCardMine(tipCard).cardCount(1);
        uint256 cntC = ITIPCardMine(tipCard).cardCount(2);
        // 爆块节点15%按权重1:3:10分配（A=1份, B=3份, C=10份, 共14份）
        uint256 shareA = _amount * 1 / 14;
        uint256 shareB = _amount * 3 / 14;
        uint256 shareC = _amount - shareA - shareB;
        if (cntA > 0) nA[0] += shareA / cntA;
        if (cntB > 0) nA[1] += shareB / cntB;
        if (cntC > 0) nA[2] += shareC / cntC;
    }

    function claimNodeReward(uint8 _type) external nonReentrant {
        require(stakeCore != address(0), "!sc");
        require(tipCard != address(0), "!card");
        require(!ITIPStakeCoreRead(stakeCore).isBlacklisted(msg.sender), "blk");
        require(_type < 3, "!t");
        uint256 ct = ITIPCardMine(tipCard).userCardType(msg.sender);
        require(ct == _type + 1, "!card");
        uint256 reward = nA[_type] - userNftF[msg.sender][_type];
        if (reward > 0) {
            userNftF[msg.sender][_type] = nA[_type];
            totalNodeRewardClaimed[msg.sender] += reward;
            tipToken.safeTransfer(msg.sender, reward);
            emit NodeRewardClaimed(msg.sender, _type, reward);
        }
    }

    // ============ 单币质押（从 StakeCore 迁入） ============

    /// @notice 由 StakeCore 转发调用（Core/Token 卖出税 → StakeCore → Mine）
    function distributeSellFee(uint256 _a) external {
        require(msg.sender == stakeCore || msg.sender == owner() || msg.sender == adminContract, "!a");
        for (uint8 i = 0; i < 4; i++) {
            if (tS[i] > 0) sA[i] += _a * stakeWeights[i] / 50 / tS[i];
        }
        emit SellFeeDistributed(_a);
    }

    function stakeTIP(uint8 _t, uint256 _a) external nonReentrant {
        require(_t < 4 && _a > 0, "!t");
        require(stakeCore == address(0) || !ITIPStakeCoreRead(stakeCore).isBlacklisted(msg.sender), "blk");
        tipToken.safeTransferFrom(msg.sender, address(this), _a);
        _csR(msg.sender, _t);
        sAmt[msg.sender][_t] += _a;
        tS[_t] += _a;
        sDebt[msg.sender][_t] = sAmt[msg.sender][_t] * sA[_t];
        sTime[msg.sender][_t] = block.timestamp;
        emit TIPStaked(msg.sender, _t, _a);
    }

    function unstakeTIP(uint8 _t) external nonReentrant {
        require(_t < 4 && sAmt[msg.sender][_t] > 0, "!s");
        require(block.timestamp >= sTime[msg.sender][_t] + stakeDurations[_t], "!time");
        // 黑名单用户可取回本金，但不领取奖励（奖励留在 Mine 合约）
        if (stakeCore == address(0) || !ITIPStakeCoreRead(stakeCore).isBlacklisted(msg.sender)) {
            _csR(msg.sender, _t);
        }
        uint256 a = sAmt[msg.sender][_t];
        tS[_t] -= a;
        sAmt[msg.sender][_t] = 0;
        sDebt[msg.sender][_t] = 0;
        tipToken.safeTransfer(msg.sender, a);
        emit TIPUnstaked(msg.sender, _t, a);
    }

    function claimStakeReward(uint8 _t) external nonReentrant {
        require(stakeCore == address(0) || !ITIPStakeCoreRead(stakeCore).isBlacklisted(msg.sender), "blk");
        _csR(msg.sender, _t);
    }

    function pendingStakeReward(address _u, uint8 _t) external view returns (uint256) {
        if (sAmt[_u][_t] == 0) return 0;
        return sAmt[_u][_t] * sA[_t] - sDebt[_u][_t];
    }

    function _csR(address _u, uint8 _t) internal {
        if (sAmt[_u][_t] > 0 && sA[_t] > 0) {
            uint256 r = sAmt[_u][_t] * sA[_t] - sDebt[_u][_t];
            if (r > 0) {
                sDebt[_u][_t] = sAmt[_u][_t] * sA[_t];
                tipToken.safeTransfer(_u, r);
                emit StakeRewardClaimed(_u, _t, r);
            }
        }
    }

    // ============ 紧急提取 ============
    function emergencyWithdraw(address token, address to, uint256 amount) external onlyOwnerOrAdmin {
        if (token == address(0)) { payable(to).transfer(amount); }
        else { IERC20(token).transfer(to, amount); }
    }

    receive() external payable {}
}

