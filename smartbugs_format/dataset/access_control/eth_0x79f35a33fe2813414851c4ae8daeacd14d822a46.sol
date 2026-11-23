// File: npm/@openzeppelin/contracts@5.6.1/token/ERC20/IERC20.sol
// SPDX-License-Identifier: MIT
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

// File: npm/@openzeppelin/contracts@5.6.1/interfaces/IERC20.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (interfaces/IERC20.sol)

pragma solidity >=0.4.16;



// File: npm/@openzeppelin/contracts@5.6.1/utils/introspection/IERC165.sol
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

// File: npm/@openzeppelin/contracts@5.6.1/interfaces/IERC165.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (interfaces/IERC165.sol)

pragma solidity >=0.4.16;



// File: npm/@openzeppelin/contracts@5.6.1/interfaces/IERC1363.sol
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

// File: npm/@openzeppelin/contracts@5.6.1/token/ERC20/extensions/IERC20Metadata.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (token/ERC20/extensions/IERC20Metadata.sol)

pragma solidity >=0.6.2;



/**
 * @dev Interface for the optional metadata functions from the ERC-20 standard.
 */
interface IERC20Metadata is IERC20 {
    /**
     * @dev Returns the name of the token.
     */
    function name() external view returns (string memory);

    /**
     * @dev Returns the symbol of the token.
     */
    function symbol() external view returns (string memory);

    /**
     * @dev Returns the decimals places of the token.
     */
    function decimals() external view returns (uint8);
}

// File: npm/@openzeppelin/contracts@5.6.1/token/ERC20/utils/SafeERC20.sol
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

// File: npm/@openzeppelin/contracts@5.6.1/token/ERC721/IERC721Receiver.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (token/ERC721/IERC721Receiver.sol)

pragma solidity >=0.5.0;

/**
 * @title ERC-721 token receiver interface
 * @dev Interface for any contract that wants to support safeTransfers
 * from ERC-721 asset contracts.
 */
interface IERC721Receiver {
    /**
     * @dev Whenever an {IERC721} `tokenId` token is transferred to this contract via {IERC721-safeTransferFrom}
     * by `operator` from `from`, this function is called.
     *
     * It must return its Solidity selector to confirm the token transfer.
     * If any other value is returned or the interface is not implemented by the recipient, the transfer will be
     * reverted.
     *
     * The selector can be obtained in Solidity with `IERC721Receiver.onERC721Received.selector`.
     */
    function onERC721Received(
        address operator,
        address from,
        uint256 tokenId,
        bytes calldata data
    ) external returns (bytes4);
}

// File: npm/@openzeppelin/contracts@5.6.1/utils/Context.sol
// SPDX-License: MIT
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

// File: npm/@openzeppelin/contracts@5.6.1/utils/math/SafeCast.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.6.0) (utils/math/SafeCast.sol)
// This file was procedurally generated from scripts/generate/templates/SafeCast.js.

pragma solidity ^0.8.20;

/**
 * @dev Wrappers over Solidity's uintXX/intXX/bool casting operators with added overflow
 * checks.
 *
 * Downcasting from uint256/int256 in Solidity does not revert on overflow. This can
 * easily result in undesired exploitation or bugs, since developers usually
 * assume that overflows raise errors. `SafeCast` restores this intuition by
 * reverting the transaction when such an operation overflows.
 *
 * Using this library instead of the unchecked operations eliminates an entire
 * class of bugs, so it's recommended to use it always.
 */
library SafeCast {
    /**
     * @dev Value doesn't fit in a uint of `bits` size.
     */
    error SafeCastOverflowedUintDowncast(uint8 bits, uint256 value);

    /**
     * @dev An int value doesn't fit in a uint of `bits` size.
     */
    error SafeCastOverflowedIntToUint(int256 value);

    /**
     * @dev Value doesn't fit in an int of `bits` size.
     */
    error SafeCastOverflowedIntDowncast(uint8 bits, int256 value);

    /**
     * @dev A uint value doesn't fit in an int of `bits` size.
     */
    error SafeCastOverflowedUintToInt(uint256 value);

    /**
     * @dev Returns the downcasted uint248 from uint256, reverting on
     * overflow (when the input is greater than largest uint248).
     *
     * Counterpart to Solidity's `uint248` operator.
     *
     * Requirements:
     *
     * - input must fit into 248 bits
     */
    function toUint248(uint256 value) internal pure returns (uint248) {
        if (value > type(uint248).max) {
            revert SafeCastOverflowedUintDowncast(248, value);
        }
        return uint248(value);
    }

    /**
     * @dev Returns the downcasted uint240 from uint256, reverting on
     * overflow (when the input is greater than largest uint240).
     *
     * Counterpart to Solidity's `uint240` operator.
     *
     * Requirements:
     *
     * - input must fit into 240 bits
     */
    function toUint240(uint256 value) internal pure returns (uint240) {
        if (value > type(uint240).max) {
            revert SafeCastOverflowedUintDowncast(240, value);
        }
        return uint240(value);
    }

    /**
     * @dev Returns the downcasted uint232 from uint256, reverting on
     * overflow (when the input is greater than largest uint232).
     *
     * Counterpart to Solidity's `uint232` operator.
     *
     * Requirements:
     *
     * - input must fit into 232 bits
     */
    function toUint232(uint256 value) internal pure returns (uint232) {
        if (value > type(uint232).max) {
            revert SafeCastOverflowedUintDowncast(232, value);
        }
        return uint232(value);
    }

    /**
     * @dev Returns the downcasted uint224 from uint256, reverting on
     * overflow (when the input is greater than largest uint224).
     *
     * Counterpart to Solidity's `uint224` operator.
     *
     * Requirements:
     *
     * - input must fit into 224 bits
     */
    function toUint224(uint256 value) internal pure returns (uint224) {
        if (value > type(uint224).max) {
            revert SafeCastOverflowedUintDowncast(224, value);
        }
        return uint224(value);
    }

    /**
     * @dev Returns the downcasted uint216 from uint256, reverting on
     * overflow (when the input is greater than largest uint216).
     *
     * Counterpart to Solidity's `uint216` operator.
     *
     * Requirements:
     *
     * - input must fit into 216 bits
     */
    function toUint216(uint256 value) internal pure returns (uint216) {
        if (value > type(uint216).max) {
            revert SafeCastOverflowedUintDowncast(216, value);
        }
        return uint216(value);
    }

    /**
     * @dev Returns the downcasted uint208 from uint256, reverting on
     * overflow (when the input is greater than largest uint208).
     *
     * Counterpart to Solidity's `uint208` operator.
     *
     * Requirements:
     *
     * - input must fit into 208 bits
     */
    function toUint208(uint256 value) internal pure returns (uint208) {
        if (value > type(uint208).max) {
            revert SafeCastOverflowedUintDowncast(208, value);
        }
        return uint208(value);
    }

    /**
     * @dev Returns the downcasted uint200 from uint256, reverting on
     * overflow (when the input is greater than largest uint200).
     *
     * Counterpart to Solidity's `uint200` operator.
     *
     * Requirements:
     *
     * - input must fit into 200 bits
     */
    function toUint200(uint256 value) internal pure returns (uint200) {
        if (value > type(uint200).max) {
            revert SafeCastOverflowedUintDowncast(200, value);
        }
        return uint200(value);
    }

    /**
     * @dev Returns the downcasted uint192 from uint256, reverting on
     * overflow (when the input is greater than largest uint192).
     *
     * Counterpart to Solidity's `uint192` operator.
     *
     * Requirements:
     *
     * - input must fit into 192 bits
     */
    function toUint192(uint256 value) internal pure returns (uint192) {
        if (value > type(uint192).max) {
            revert SafeCastOverflowedUintDowncast(192, value);
        }
        return uint192(value);
    }

    /**
     * @dev Returns the downcasted uint184 from uint256, reverting on
     * overflow (when the input is greater than largest uint184).
     *
     * Counterpart to Solidity's `uint184` operator.
     *
     * Requirements:
     *
     * - input must fit into 184 bits
     */
    function toUint184(uint256 value) internal pure returns (uint184) {
        if (value > type(uint184).max) {
            revert SafeCastOverflowedUintDowncast(184, value);
        }
        return uint184(value);
    }

    /**
     * @dev Returns the downcasted uint176 from uint256, reverting on
     * overflow (when the input is greater than largest uint176).
     *
     * Counterpart to Solidity's `uint176` operator.
     *
     * Requirements:
     *
     * - input must fit into 176 bits
     */
    function toUint176(uint256 value) internal pure returns (uint176) {
        if (value > type(uint176).max) {
            revert SafeCastOverflowedUintDowncast(176, value);
        }
        return uint176(value);
    }

    /**
     * @dev Returns the downcasted uint168 from uint256, reverting on
     * overflow (when the input is greater than largest uint168).
     *
     * Counterpart to Solidity's `uint168` operator.
     *
     * Requirements:
     *
     * - input must fit into 168 bits
     */
    function toUint168(uint256 value) internal pure returns (uint168) {
        if (value > type(uint168).max) {
            revert SafeCastOverflowedUintDowncast(168, value);
        }
        return uint168(value);
    }

    /**
     * @dev Returns the downcasted uint160 from uint256, reverting on
     * overflow (when the input is greater than largest uint160).
     *
     * Counterpart to Solidity's `uint160` operator.
     *
     * Requirements:
     *
     * - input must fit into 160 bits
     */
    function toUint160(uint256 value) internal pure returns (uint160) {
        if (value > type(uint160).max) {
            revert SafeCastOverflowedUintDowncast(160, value);
        }
        return uint160(value);
    }

    /**
     * @dev Returns the downcasted uint152 from uint256, reverting on
     * overflow (when the input is greater than largest uint152).
     *
     * Counterpart to Solidity's `uint152` operator.
     *
     * Requirements:
     *
     * - input must fit into 152 bits
     */
    function toUint152(uint256 value) internal pure returns (uint152) {
        if (value > type(uint152).max) {
            revert SafeCastOverflowedUintDowncast(152, value);
        }
        return uint152(value);
    }

    /**
     * @dev Returns the downcasted uint144 from uint256, reverting on
     * overflow (when the input is greater than largest uint144).
     *
     * Counterpart to Solidity's `uint144` operator.
     *
     * Requirements:
     *
     * - input must fit into 144 bits
     */
    function toUint144(uint256 value) internal pure returns (uint144) {
        if (value > type(uint144).max) {
            revert SafeCastOverflowedUintDowncast(144, value);
        }
        return uint144(value);
    }

    /**
     * @dev Returns the downcasted uint136 from uint256, reverting on
     * overflow (when the input is greater than largest uint136).
     *
     * Counterpart to Solidity's `uint136` operator.
     *
     * Requirements:
     *
     * - input must fit into 136 bits
     */
    function toUint136(uint256 value) internal pure returns (uint136) {
        if (value > type(uint136).max) {
            revert SafeCastOverflowedUintDowncast(136, value);
        }
        return uint136(value);
    }

    /**
     * @dev Returns the downcasted uint128 from uint256, reverting on
     * overflow (when the input is greater than largest uint128).
     *
     * Counterpart to Solidity's `uint128` operator.
     *
     * Requirements:
     *
     * - input must fit into 128 bits
     */
    function toUint128(uint256 value) internal pure returns (uint128) {
        if (value > type(uint128).max) {
            revert SafeCastOverflowedUintDowncast(128, value);
        }
        return uint128(value);
    }

    /**
     * @dev Returns the downcasted uint120 from uint256, reverting on
     * overflow (when the input is greater than largest uint120).
     *
     * Counterpart to Solidity's `uint120` operator.
     *
     * Requirements:
     *
     * - input must fit into 120 bits
     */
    function toUint120(uint256 value) internal pure returns (uint120) {
        if (value > type(uint120).max) {
            revert SafeCastOverflowedUintDowncast(120, value);
        }
        return uint120(value);
    }

    /**
     * @dev Returns the downcasted uint112 from uint256, reverting on
     * overflow (when the input is greater than largest uint112).
     *
     * Counterpart to Solidity's `uint112` operator.
     *
     * Requirements:
     *
     * - input must fit into 112 bits
     */
    function toUint112(uint256 value) internal pure returns (uint112) {
        if (value > type(uint112).max) {
            revert SafeCastOverflowedUintDowncast(112, value);
        }
        return uint112(value);
    }

    /**
     * @dev Returns the downcasted uint104 from uint256, reverting on
     * overflow (when the input is greater than largest uint104).
     *
     * Counterpart to Solidity's `uint104` operator.
     *
     * Requirements:
     *
     * - input must fit into 104 bits
     */
    function toUint104(uint256 value) internal pure returns (uint104) {
        if (value > type(uint104).max) {
            revert SafeCastOverflowedUintDowncast(104, value);
        }
        return uint104(value);
    }

    /**
     * @dev Returns the downcasted uint96 from uint256, reverting on
     * overflow (when the input is greater than largest uint96).
     *
     * Counterpart to Solidity's `uint96` operator.
     *
     * Requirements:
     *
     * - input must fit into 96 bits
     */
    function toUint96(uint256 value) internal pure returns (uint96) {
        if (value > type(uint96).max) {
            revert SafeCastOverflowedUintDowncast(96, value);
        }
        return uint96(value);
    }

    /**
     * @dev Returns the downcasted uint88 from uint256, reverting on
     * overflow (when the input is greater than largest uint88).
     *
     * Counterpart to Solidity's `uint88` operator.
     *
     * Requirements:
     *
     * - input must fit into 88 bits
     */
    function toUint88(uint256 value) internal pure returns (uint88) {
        if (value > type(uint88).max) {
            revert SafeCastOverflowedUintDowncast(88, value);
        }
        return uint88(value);
    }

    /**
     * @dev Returns the downcasted uint80 from uint256, reverting on
     * overflow (when the input is greater than largest uint80).
     *
     * Counterpart to Solidity's `uint80` operator.
     *
     * Requirements:
     *
     * - input must fit into 80 bits
     */
    function toUint80(uint256 value) internal pure returns (uint80) {
        if (value > type(uint80).max) {
            revert SafeCastOverflowedUintDowncast(80, value);
        }
        return uint80(value);
    }

    /**
     * @dev Returns the downcasted uint72 from uint256, reverting on
     * overflow (when the input is greater than largest uint72).
     *
     * Counterpart to Solidity's `uint72` operator.
     *
     * Requirements:
     *
     * - input must fit into 72 bits
     */
    function toUint72(uint256 value) internal pure returns (uint72) {
        if (value > type(uint72).max) {
            revert SafeCastOverflowedUintDowncast(72, value);
        }
        return uint72(value);
    }

    /**
     * @dev Returns the downcasted uint64 from uint256, reverting on
     * overflow (when the input is greater than largest uint64).
     *
     * Counterpart to Solidity's `uint64` operator.
     *
     * Requirements:
     *
     * - input must fit into 64 bits
     */
    function toUint64(uint256 value) internal pure returns (uint64) {
        if (value > type(uint64).max) {
            revert SafeCastOverflowedUintDowncast(64, value);
        }
        return uint64(value);
    }

    /**
     * @dev Returns the downcasted uint56 from uint256, reverting on
     * overflow (when the input is greater than largest uint56).
     *
     * Counterpart to Solidity's `uint56` operator.
     *
     * Requirements:
     *
     * - input must fit into 56 bits
     */
    function toUint56(uint256 value) internal pure returns (uint56) {
        if (value > type(uint56).max) {
            revert SafeCastOverflowedUintDowncast(56, value);
        }
        return uint56(value);
    }

    /**
     * @dev Returns the downcasted uint48 from uint256, reverting on
     * overflow (when the input is greater than largest uint48).
     *
     * Counterpart to Solidity's `uint48` operator.
     *
     * Requirements:
     *
     * - input must fit into 48 bits
     */
    function toUint48(uint256 value) internal pure returns (uint48) {
        if (value > type(uint48).max) {
            revert SafeCastOverflowedUintDowncast(48, value);
        }
        return uint48(value);
    }

    /**
     * @dev Returns the downcasted uint40 from uint256, reverting on
     * overflow (when the input is greater than largest uint40).
     *
     * Counterpart to Solidity's `uint40` operator.
     *
     * Requirements:
     *
     * - input must fit into 40 bits
     */
    function toUint40(uint256 value) internal pure returns (uint40) {
        if (value > type(uint40).max) {
            revert SafeCastOverflowedUintDowncast(40, value);
        }
        return uint40(value);
    }

    /**
     * @dev Returns the downcasted uint32 from uint256, reverting on
     * overflow (when the input is greater than largest uint32).
     *
     * Counterpart to Solidity's `uint32` operator.
     *
     * Requirements:
     *
     * - input must fit into 32 bits
     */
    function toUint32(uint256 value) internal pure returns (uint32) {
        if (value > type(uint32).max) {
            revert SafeCastOverflowedUintDowncast(32, value);
        }
        return uint32(value);
    }

    /**
     * @dev Returns the downcasted uint24 from uint256, reverting on
     * overflow (when the input is greater than largest uint24).
     *
     * Counterpart to Solidity's `uint24` operator.
     *
     * Requirements:
     *
     * - input must fit into 24 bits
     */
    function toUint24(uint256 value) internal pure returns (uint24) {
        if (value > type(uint24).max) {
            revert SafeCastOverflowedUintDowncast(24, value);
        }
        return uint24(value);
    }

    /**
     * @dev Returns the downcasted uint16 from uint256, reverting on
     * overflow (when the input is greater than largest uint16).
     *
     * Counterpart to Solidity's `uint16` operator.
     *
     * Requirements:
     *
     * - input must fit into 16 bits
     */
    function toUint16(uint256 value) internal pure returns (uint16) {
        if (value > type(uint16).max) {
            revert SafeCastOverflowedUintDowncast(16, value);
        }
        return uint16(value);
    }

    /**
     * @dev Returns the downcasted uint8 from uint256, reverting on
     * overflow (when the input is greater than largest uint8).
     *
     * Counterpart to Solidity's `uint8` operator.
     *
     * Requirements:
     *
     * - input must fit into 8 bits
     */
    function toUint8(uint256 value) internal pure returns (uint8) {
        if (value > type(uint8).max) {
            revert SafeCastOverflowedUintDowncast(8, value);
        }
        return uint8(value);
    }

    /**
     * @dev Converts a signed int256 into an unsigned uint256.
     *
     * Requirements:
     *
     * - input must be greater than or equal to 0.
     */
    function toUint256(int256 value) internal pure returns (uint256) {
        if (value < 0) {
            revert SafeCastOverflowedIntToUint(value);
        }
        return uint256(value);
    }

    /**
     * @dev Returns the downcasted int248 from int256, reverting on
     * overflow (when the input is less than smallest int248 or
     * greater than largest int248).
     *
     * Counterpart to Solidity's `int248` operator.
     *
     * Requirements:
     *
     * - input must fit into 248 bits
     */
    function toInt248(int256 value) internal pure returns (int248 downcasted) {
        downcasted = int248(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(248, value);
        }
    }

    /**
     * @dev Returns the downcasted int240 from int256, reverting on
     * overflow (when the input is less than smallest int240 or
     * greater than largest int240).
     *
     * Counterpart to Solidity's `int240` operator.
     *
     * Requirements:
     *
     * - input must fit into 240 bits
     */
    function toInt240(int256 value) internal pure returns (int240 downcasted) {
        downcasted = int240(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(240, value);
        }
    }

    /**
     * @dev Returns the downcasted int232 from int256, reverting on
     * overflow (when the input is less than smallest int232 or
     * greater than largest int232).
     *
     * Counterpart to Solidity's `int232` operator.
     *
     * Requirements:
     *
     * - input must fit into 232 bits
     */
    function toInt232(int256 value) internal pure returns (int232 downcasted) {
        downcasted = int232(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(232, value);
        }
    }

    /**
     * @dev Returns the downcasted int224 from int256, reverting on
     * overflow (when the input is less than smallest int224 or
     * greater than largest int224).
     *
     * Counterpart to Solidity's `int224` operator.
     *
     * Requirements:
     *
     * - input must fit into 224 bits
     */
    function toInt224(int256 value) internal pure returns (int224 downcasted) {
        downcasted = int224(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(224, value);
        }
    }

    /**
     * @dev Returns the downcasted int216 from int256, reverting on
     * overflow (when the input is less than smallest int216 or
     * greater than largest int216).
     *
     * Counterpart to Solidity's `int216` operator.
     *
     * Requirements:
     *
     * - input must fit into 216 bits
     */
    function toInt216(int256 value) internal pure returns (int216 downcasted) {
        downcasted = int216(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(216, value);
        }
    }

    /**
     * @dev Returns the downcasted int208 from int256, reverting on
     * overflow (when the input is less than smallest int208 or
     * greater than largest int208).
     *
     * Counterpart to Solidity's `int208` operator.
     *
     * Requirements:
     *
     * - input must fit into 208 bits
     */
    function toInt208(int256 value) internal pure returns (int208 downcasted) {
        downcasted = int208(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(208, value);
        }
    }

    /**
     * @dev Returns the downcasted int200 from int256, reverting on
     * overflow (when the input is less than smallest int200 or
     * greater than largest int200).
     *
     * Counterpart to Solidity's `int200` operator.
     *
     * Requirements:
     *
     * - input must fit into 200 bits
     */
    function toInt200(int256 value) internal pure returns (int200 downcasted) {
        downcasted = int200(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(200, value);
        }
    }

    /**
     * @dev Returns the downcasted int192 from int256, reverting on
     * overflow (when the input is less than smallest int192 or
     * greater than largest int192).
     *
     * Counterpart to Solidity's `int192` operator.
     *
     * Requirements:
     *
     * - input must fit into 192 bits
     */
    function toInt192(int256 value) internal pure returns (int192 downcasted) {
        downcasted = int192(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(192, value);
        }
    }

    /**
     * @dev Returns the downcasted int184 from int256, reverting on
     * overflow (when the input is less than smallest int184 or
     * greater than largest int184).
     *
     * Counterpart to Solidity's `int184` operator.
     *
     * Requirements:
     *
     * - input must fit into 184 bits
     */
    function toInt184(int256 value) internal pure returns (int184 downcasted) {
        downcasted = int184(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(184, value);
        }
    }

    /**
     * @dev Returns the downcasted int176 from int256, reverting on
     * overflow (when the input is less than smallest int176 or
     * greater than largest int176).
     *
     * Counterpart to Solidity's `int176` operator.
     *
     * Requirements:
     *
     * - input must fit into 176 bits
     */
    function toInt176(int256 value) internal pure returns (int176 downcasted) {
        downcasted = int176(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(176, value);
        }
    }

    /**
     * @dev Returns the downcasted int168 from int256, reverting on
     * overflow (when the input is less than smallest int168 or
     * greater than largest int168).
     *
     * Counterpart to Solidity's `int168` operator.
     *
     * Requirements:
     *
     * - input must fit into 168 bits
     */
    function toInt168(int256 value) internal pure returns (int168 downcasted) {
        downcasted = int168(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(168, value);
        }
    }

    /**
     * @dev Returns the downcasted int160 from int256, reverting on
     * overflow (when the input is less than smallest int160 or
     * greater than largest int160).
     *
     * Counterpart to Solidity's `int160` operator.
     *
     * Requirements:
     *
     * - input must fit into 160 bits
     */
    function toInt160(int256 value) internal pure returns (int160 downcasted) {
        downcasted = int160(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(160, value);
        }
    }

    /**
     * @dev Returns the downcasted int152 from int256, reverting on
     * overflow (when the input is less than smallest int152 or
     * greater than largest int152).
     *
     * Counterpart to Solidity's `int152` operator.
     *
     * Requirements:
     *
     * - input must fit into 152 bits
     */
    function toInt152(int256 value) internal pure returns (int152 downcasted) {
        downcasted = int152(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(152, value);
        }
    }

    /**
     * @dev Returns the downcasted int144 from int256, reverting on
     * overflow (when the input is less than smallest int144 or
     * greater than largest int144).
     *
     * Counterpart to Solidity's `int144` operator.
     *
     * Requirements:
     *
     * - input must fit into 144 bits
     */
    function toInt144(int256 value) internal pure returns (int144 downcasted) {
        downcasted = int144(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(144, value);
        }
    }

    /**
     * @dev Returns the downcasted int136 from int256, reverting on
     * overflow (when the input is less than smallest int136 or
     * greater than largest int136).
     *
     * Counterpart to Solidity's `int136` operator.
     *
     * Requirements:
     *
     * - input must fit into 136 bits
     */
    function toInt136(int256 value) internal pure returns (int136 downcasted) {
        downcasted = int136(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(136, value);
        }
    }

    /**
     * @dev Returns the downcasted int128 from int256, reverting on
     * overflow (when the input is less than smallest int128 or
     * greater than largest int128).
     *
     * Counterpart to Solidity's `int128` operator.
     *
     * Requirements:
     *
     * - input must fit into 128 bits
     */
    function toInt128(int256 value) internal pure returns (int128 downcasted) {
        downcasted = int128(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(128, value);
        }
    }

    /**
     * @dev Returns the downcasted int120 from int256, reverting on
     * overflow (when the input is less than smallest int120 or
     * greater than largest int120).
     *
     * Counterpart to Solidity's `int120` operator.
     *
     * Requirements:
     *
     * - input must fit into 120 bits
     */
    function toInt120(int256 value) internal pure returns (int120 downcasted) {
        downcasted = int120(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(120, value);
        }
    }

    /**
     * @dev Returns the downcasted int112 from int256, reverting on
     * overflow (when the input is less than smallest int112 or
     * greater than largest int112).
     *
     * Counterpart to Solidity's `int112` operator.
     *
     * Requirements:
     *
     * - input must fit into 112 bits
     */
    function toInt112(int256 value) internal pure returns (int112 downcasted) {
        downcasted = int112(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(112, value);
        }
    }

    /**
     * @dev Returns the downcasted int104 from int256, reverting on
     * overflow (when the input is less than smallest int104 or
     * greater than largest int104).
     *
     * Counterpart to Solidity's `int104` operator.
     *
     * Requirements:
     *
     * - input must fit into 104 bits
     */
    function toInt104(int256 value) internal pure returns (int104 downcasted) {
        downcasted = int104(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(104, value);
        }
    }

    /**
     * @dev Returns the downcasted int96 from int256, reverting on
     * overflow (when the input is less than smallest int96 or
     * greater than largest int96).
     *
     * Counterpart to Solidity's `int96` operator.
     *
     * Requirements:
     *
     * - input must fit into 96 bits
     */
    function toInt96(int256 value) internal pure returns (int96 downcasted) {
        downcasted = int96(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(96, value);
        }
    }

    /**
     * @dev Returns the downcasted int88 from int256, reverting on
     * overflow (when the input is less than smallest int88 or
     * greater than largest int88).
     *
     * Counterpart to Solidity's `int88` operator.
     *
     * Requirements:
     *
     * - input must fit into 88 bits
     */
    function toInt88(int256 value) internal pure returns (int88 downcasted) {
        downcasted = int88(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(88, value);
        }
    }

    /**
     * @dev Returns the downcasted int80 from int256, reverting on
     * overflow (when the input is less than smallest int80 or
     * greater than largest int80).
     *
     * Counterpart to Solidity's `int80` operator.
     *
     * Requirements:
     *
     * - input must fit into 80 bits
     */
    function toInt80(int256 value) internal pure returns (int80 downcasted) {
        downcasted = int80(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(80, value);
        }
    }

    /**
     * @dev Returns the downcasted int72 from int256, reverting on
     * overflow (when the input is less than smallest int72 or
     * greater than largest int72).
     *
     * Counterpart to Solidity's `int72` operator.
     *
     * Requirements:
     *
     * - input must fit into 72 bits
     */
    function toInt72(int256 value) internal pure returns (int72 downcasted) {
        downcasted = int72(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(72, value);
        }
    }

    /**
     * @dev Returns the downcasted int64 from int256, reverting on
     * overflow (when the input is less than smallest int64 or
     * greater than largest int64).
     *
     * Counterpart to Solidity's `int64` operator.
     *
     * Requirements:
     *
     * - input must fit into 64 bits
     */
    function toInt64(int256 value) internal pure returns (int64 downcasted) {
        downcasted = int64(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(64, value);
        }
    }

    /**
     * @dev Returns the downcasted int56 from int256, reverting on
     * overflow (when the input is less than smallest int56 or
     * greater than largest int56).
     *
     * Counterpart to Solidity's `int56` operator.
     *
     * Requirements:
     *
     * - input must fit into 56 bits
     */
    function toInt56(int256 value) internal pure returns (int56 downcasted) {
        downcasted = int56(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(56, value);
        }
    }

    /**
     * @dev Returns the downcasted int48 from int256, reverting on
     * overflow (when the input is less than smallest int48 or
     * greater than largest int48).
     *
     * Counterpart to Solidity's `int48` operator.
     *
     * Requirements:
     *
     * - input must fit into 48 bits
     */
    function toInt48(int256 value) internal pure returns (int48 downcasted) {
        downcasted = int48(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(48, value);
        }
    }

    /**
     * @dev Returns the downcasted int40 from int256, reverting on
     * overflow (when the input is less than smallest int40 or
     * greater than largest int40).
     *
     * Counterpart to Solidity's `int40` operator.
     *
     * Requirements:
     *
     * - input must fit into 40 bits
     */
    function toInt40(int256 value) internal pure returns (int40 downcasted) {
        downcasted = int40(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(40, value);
        }
    }

    /**
     * @dev Returns the downcasted int32 from int256, reverting on
     * overflow (when the input is less than smallest int32 or
     * greater than largest int32).
     *
     * Counterpart to Solidity's `int32` operator.
     *
     * Requirements:
     *
     * - input must fit into 32 bits
     */
    function toInt32(int256 value) internal pure returns (int32 downcasted) {
        downcasted = int32(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(32, value);
        }
    }

    /**
     * @dev Returns the downcasted int24 from int256, reverting on
     * overflow (when the input is less than smallest int24 or
     * greater than largest int24).
     *
     * Counterpart to Solidity's `int24` operator.
     *
     * Requirements:
     *
     * - input must fit into 24 bits
     */
    function toInt24(int256 value) internal pure returns (int24 downcasted) {
        downcasted = int24(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(24, value);
        }
    }

    /**
     * @dev Returns the downcasted int16 from int256, reverting on
     * overflow (when the input is less than smallest int16 or
     * greater than largest int16).
     *
     * Counterpart to Solidity's `int16` operator.
     *
     * Requirements:
     *
     * - input must fit into 16 bits
     */
    function toInt16(int256 value) internal pure returns (int16 downcasted) {
        downcasted = int16(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(16, value);
        }
    }

    /**
     * @dev Returns the downcasted int8 from int256, reverting on
     * overflow (when the input is less than smallest int8 or
     * greater than largest int8).
     *
     * Counterpart to Solidity's `int8` operator.
     *
     * Requirements:
     *
     * - input must fit into 8 bits
     */
    function toInt8(int256 value) internal pure returns (int8 downcasted) {
        downcasted = int8(value);
        if (downcasted != value) {
            revert SafeCastOverflowedIntDowncast(8, value);
        }
    }

    /**
     * @dev Converts an unsigned uint256 into a signed int256.
     *
     * Requirements:
     *
     * - input must be less than or equal to maxInt256.
     */
    function toInt256(uint256 value) internal pure returns (int256) {
        // Note: Unsafe cast below is okay because `type(int256).max` is guaranteed to be positive
        if (value > uint256(type(int256).max)) {
            revert SafeCastOverflowedUintToInt(value);
        }
        return int256(value);
    }

    /**
     * @dev Cast a boolean (false or true) to a uint256 (0 or 1) with no jump.
     */
    function toUint(bool b) internal pure returns (uint256 u) {
        assembly ("memory-safe") {
            u := iszero(iszero(b))
        }
    }
}

// File: project/contracts/interfaces/dex/IPoolManager.sol
// SPDX-License: MIT
pragma solidity 0.8.28;

/**
 * @dev The Uniswap v4 `PoolManager`.
 */
interface IPoolManager {
    /**
     * @dev Identifies a pool: the two tokens sorted by address, the fee tier, its tick spacing
     * and the hooks contract (zero for a hookless pool).
     */
    struct PoolKey {
        address currency0;
        address currency1;
        uint24 fee;
        int24 tickSpacing;
        address hooks;
    }

    /**
     * @dev Parameters of {modifyLiquidity}: the tick range, the signed amount of liquidity to
     * add or remove, and a salt separating positions of one owner on the same range.
     */
    struct ModifyLiquidityParams {
        int24 tickLower;
        int24 tickUpper;
        int256 liquidityDelta;
        bytes32 salt;
    }

    /**
     * @dev Parameters of {swap}: `zeroForOne` picks the direction (true sells currency0),
     * `amountSpecified` is negative for exact input and positive for exact output,
     * `sqrtPriceLimitX96` is the price at which the swap stops.
     */
    struct SwapParams {
        bool zeroForOne;
        int256 amountSpecified;
        uint160 sqrtPriceLimitX96;
    }

    /**
     * @dev Opens the manager for the duration of one call to `msg.sender`'s `unlockCallback(data)`;
     * all pool operations happen inside, and every balance must be settled before it returns.
     */
    function unlock(bytes calldata data) external returns (bytes memory);

    /**
     * @dev Adds or removes liquidity. `callerDelta` is the full balance change including fees,
     * `feesAccrued` the fee part alone.
     */
    function modifyLiquidity(
        PoolKey memory key,
        ModifyLiquidityParams memory params,
        bytes calldata hookData
    ) external returns (int256 callerDelta, int256 feesAccrued);

    /**
     * @dev Swaps within one pool and returns the resulting balance delta.
     */
    function swap(PoolKey memory key, SwapParams memory params, bytes calldata hookData) external returns (int256 swapDelta);

    /**
     * @dev Snapshots the manager's balance of `currency` so the next {settle} can measure what was paid in.
     */
    function sync(address currency) external;

    /**
     * @dev Settles a debt with the tokens transferred in since {sync}; returns the amount credited.
     */
    function settle() external payable returns (uint256 paid);

    /**
     * @dev Pays out `amount` of `currency` owed to the caller.
     */
    function take(address currency, address to, uint256 amount) external;

    /**
     * @dev Reads a raw storage slot of the manager.
     */
    function extsload(bytes32 slot) external view returns (bytes32 value);
}

/**
 * @dev Implemented by callers of {IPoolManager.unlock}; the manager calls back with the same `data`.
 */
interface IUnlockCallback {
    function unlockCallback(bytes calldata data) external returns (bytes memory);
}

// File: project/contracts/DexBase.sol
// SPDX-License: MIT
pragma solidity 0.8.28;



abstract contract DexBase {
    struct Config {
        address usdt;
        address usdc;
        address wbtc;
        address weth;
        address uniV3Factory;
        address uniV3PositionManager;
        address uniV3Router;
        address pancakeV3Factory;
        address pancakeV3PositionManager;
        address pancakeV3Router;
        address uniV4PoolManager;
    }

    enum Dex {
        UniswapV3,
        PancakeV3,
        UniswapV4
    }

    struct V3MintParams {
        Dex dex;
        address token0;
        address token1;
        uint24 fee;
        int24 tickLower;
        int24 tickUpper;
        uint256 amount0;
        uint256 amount1;
        uint256 amount0Min;
        uint256 amount1Min;
    }

    struct V4Position {
        IPoolManager.PoolKey key;
        int24 tickLower;
        int24 tickUpper;
        uint256 liquidity;
    }

    struct Store {
        address base;
        uint256 dexSellCap;
        uint256 dexSold;
        Config config;

        mapping(bytes32 positionId => V4Position) v4Positions;
    }

    // keccak256("dex.base.store") - 1
    bytes32 private constant STORE_SLOT = 0x61bd53f0a65728bdc7104173bbf7d4c06ffcedce7cc582891262b3e0cf8c62c6;

    event V3Minted(
        Dex indexed dex,
        uint256 indexed tokenId,
        address token0,
        address token1,
        uint24 fee,
        int24 tickLower,
        int24 tickUpper,
        uint256 liquidity,
        uint256 amount0,
        uint256 amount1
    );
    event V3Increased(Dex indexed dex, uint256 indexed tokenId, uint256 liquidity, uint256 amount0, uint256 amount1);

    event V3Decreased(
        Dex indexed dex,
        uint256 indexed tokenId,
        uint256 liquidity,
        uint256 amount0,
        uint256 amount1,
        uint256 fees0,
        uint256 fees1,
        bool burned
    );

    event V4PositionOpened(
        bytes32 indexed positionId,
        address currency0,
        address currency1,
        uint24 fee,
        int24 tickSpacing,
        int24 tickLower,
        int24 tickUpper
    );

    event V4Modified(
        bytes32 indexed positionId,
        int256 liquidityDelta,
        uint256 amount0,
        uint256 amount1,
        uint256 fees0,
        uint256 fees1
    );

    event V4PositionClosed(bytes32 indexed positionId);
    event Swapped(Dex indexed dex, address indexed tokenIn, address indexed tokenOut, uint256 amountIn, uint256 amountOut);

    error ZeroDexAddress();
    error ZeroDexAmount();
    error DexSellCapExceeded(uint256 sold, uint256 cap);
    error TokenNotAllowed(address token);
    error UnsortedPair(address token0, address token1);
    error SamePair(address token);
    error NotV3(Dex dex);
    error PoolNotFound();
    error HookedPool(address hooks);
    error InsufficientLiquidity(uint256 available, uint256 requested);
    error UnknownPosition(bytes32 positionId);
    error ForeignPosition(uint256 tokenId);
    error AmountExceedsMax(uint256 amount, uint256 max);
    error AmountBelowMin(uint256 amount, uint256 min);
    error NotPoolManager(address caller);
    error NotSelf(address caller);
    error AlreadyInitialized();

    function _store() internal pure returns (Store storage s) {
        assembly ("memory-safe") {
            s.slot := STORE_SLOT
        }
    }

    function isAllowedToken(address token) public view returns (bool) {
        Store storage s = _store();
        Config storage c = s.config;
        return token == s.base || token == c.usdt || token == c.usdc || token == c.wbtc || token == c.weth;
    }
}

// File: project/contracts/interfaces/dex/IUniswapV3Factory.sol
// SPDX-License: MIT
pragma solidity 0.8.28;

/**
 * @dev Uniswap v3 and PancakeSwap v3 factories share this call.
 */
interface IUniswapV3Factory {
    /**
     * @dev Returns the pool for a pair and fee tier, zero when none exists; token order is free.
     */
    function getPool(address tokenA, address tokenB, uint24 fee) external view returns (address pool);
}

// File: project/contracts/interfaces/dex/INonfungiblePositionManager.sol
// SPDX-License: MIT
pragma solidity 0.8.28;

/**
 * @dev The Uniswap v3 / PancakeSwap v3 position manager.
 */
interface INonfungiblePositionManager {
    /**
     * @dev Parameters of {mint}. `token0`, `token1` and `fee` identify the pool;
     * `tickLower`/`tickUpper` set the range; the `Desired` amounts are offered and the `Min`
     * amounts are the least the call may consume; `recipient` gets the NFT.
     */
    struct MintParams {
        address token0;
        address token1;
        uint24 fee;
        int24 tickLower;
        int24 tickUpper;
        uint256 amount0Desired;
        uint256 amount1Desired;
        uint256 amount0Min;
        uint256 amount1Min;
        address recipient;
        uint256 deadline;
    }

    /**
     * @dev Parameters of {increaseLiquidity}: the position, the amounts offered and the least
     * amounts the call may consume.
     */
    struct IncreaseLiquidityParams {
        uint256 tokenId;
        uint256 amount0Desired;
        uint256 amount1Desired;
        uint256 amount0Min;
        uint256 amount1Min;
        uint256 deadline;
    }

    /**
     * @dev Parameters of {decreaseLiquidity}: the position, the liquidity to remove and the
     * least principal it must release.
     */
    struct DecreaseLiquidityParams {
        uint256 tokenId;
        uint128 liquidity;
        uint256 amount0Min;
        uint256 amount1Min;
        uint256 deadline;
    }

    /**
     * @dev Parameters of {collect}: the position, the receiver and caps on how much of what
     * is owed to take.
     */
    struct CollectParams {
        uint256 tokenId;
        address recipient;
        uint128 amount0Max;
        uint128 amount1Max;
    }

    /**
     * @dev Creates a position and mints its NFT to `recipient`; returns the token id, the
     * liquidity and the amounts actually consumed.
     */
    function mint(
        MintParams calldata params
    ) external payable returns (uint256 tokenId, uint128 liquidity, uint256 amount0, uint256 amount1);

    /**
     * @dev Adds liquidity to an existing position. Checks no ownership: anyone paying the tokens
     * tops up whosever NFT it is — callers guard the owner themselves.
     */
    function increaseLiquidity(
        IncreaseLiquidityParams calldata params
    ) external payable returns (uint128 liquidity, uint256 amount0, uint256 amount1);

    /**
     * @dev Removes liquidity and returns the principal released; transfers nothing — the amounts
     * become owed to the position and are paid by {collect}.
     */
    function decreaseLiquidity(
        DecreaseLiquidityParams calldata params
    ) external payable returns (uint256 amount0, uint256 amount1);

    /**
     * @dev Transfers what the position is owed — released principal plus accrued fees — and
     * returns what was actually paid.
     */
    function collect(CollectParams calldata params) external payable returns (uint256 amount0, uint256 amount1);

    /**
     * @dev Burns the NFT of a position holding no liquidity and nothing owed.
     */
    function burn(uint256 tokenId) external payable;

    /**
     * @dev Returns the owner of position `tokenId` (plain ERC721).
     */
    function ownerOf(uint256 tokenId) external view returns (address owner);

    /**
     * @dev Returns the full book of position `tokenId`: the pool, the range, the liquidity and
     * what it is owed.
     */
    function positions(
        uint256 tokenId
    )
        external
        view
        returns (
            uint96 nonce,
            address operator,
            address token0,
            address token1,
            uint24 fee,
            int24 tickLower,
            int24 tickUpper,
            uint128 liquidity,
            uint256 feeGrowthInside0LastX128,
            uint256 feeGrowthInside1LastX128,
            uint128 tokensOwed0,
            uint128 tokensOwed1
        );
}

// File: project/contracts/interfaces/dex/IV3SwapRouter.sol
// SPDX-License: MIT
pragma solidity 0.8.28;

/**
 * @dev Uniswap `SwapRouter02` and PancakeSwap `SmartRouter` single-pool swap.
 */
interface IV3SwapRouter {
    /**
     * @dev Parameters of {exactInputSingle}. `tokenIn`, `tokenOut` and `fee` identify the pool;
     * `recipient` receives the output; `amountIn` is the input to spend, zero meaning the
     * router's own balance; `amountOutMinimum` is the least acceptable output;
     * `sqrtPriceLimitX96` bounds the price, zero for no bound.
     */
    struct ExactInputSingleParams {
        address tokenIn;
        address tokenOut;
        uint24 fee;
        address recipient;
        uint256 amountIn;
        uint256 amountOutMinimum;
        uint160 sqrtPriceLimitX96;
    }

    /**
     * @dev Swaps an exact input within one pool and returns the output amount.
     */
    function exactInputSingle(ExactInputSingleParams calldata params) external payable returns (uint256 amountOut);
}

// File: project/contracts/DexModule.sol
// SPDX-License: MIT
pragma solidity 0.8.28;











contract DexModule is DexBase {
    using SafeERC20 for IERC20;
    using SafeCast for uint256;
    using SafeCast for int256;

    enum V4Op {
        Modify,
        Swap
    }

    uint160 private constant MIN_SQRT_PRICE = 4295128739;
    uint160 private constant MAX_SQRT_PRICE = 1461446703485210103287273052203988822378723970342;

    uint256 private constant POOLS_SLOT = 6;

    modifier onlySelf() {
        require(msg.sender == address(this), NotSelf(msg.sender));
        _;
    }

    function init(address base, uint256 dexSellCap, Config calldata config) external {
        Store storage s = _store();
        require(s.base == address(0), AlreadyInitialized());
        require(
            base != address(0) &&
                config.usdt != address(0) &&
                config.usdc != address(0) &&
                config.wbtc != address(0) &&
                config.weth != address(0) &&
                config.uniV3Factory != address(0) &&
                config.uniV3PositionManager != address(0) &&
                config.uniV3Router != address(0) &&
                config.pancakeV3Factory != address(0) &&
                config.pancakeV3PositionManager != address(0) &&
                config.pancakeV3Router != address(0) &&
                config.uniV4PoolManager != address(0),
            ZeroDexAddress()
        );

        s.base = base;
        s.dexSellCap = dexSellCap;
        s.config = config;
    }

    function v3Mint(V3MintParams calldata p) external onlySelf returns (uint256 tokenId, uint256 liquidity) {
        (, INonfungiblePositionManager positionManager, ) = _v3(p.dex);
        _requireV3Pool(p.dex, p.token0, p.token1, p.fee);

        IERC20(p.token0).forceApprove(address(positionManager), p.amount0);
        IERC20(p.token1).forceApprove(address(positionManager), p.amount1);

        uint256 used0;
        uint256 used1;
        (tokenId, liquidity, used0, used1) = positionManager.mint(
            INonfungiblePositionManager.MintParams({
                token0: p.token0,
                token1: p.token1,
                fee: p.fee,
                tickLower: p.tickLower,
                tickUpper: p.tickUpper,
                amount0Desired: p.amount0,
                amount1Desired: p.amount1,
                amount0Min: p.amount0Min,
                amount1Min: p.amount1Min,
                recipient: address(this),
                deadline: block.timestamp
            })
        );

        IERC20(p.token0).forceApprove(address(positionManager), 0);
        IERC20(p.token1).forceApprove(address(positionManager), 0);

        _countSold(p.token0, used0);
        _countSold(p.token1, used1);

        emit V3Minted(p.dex, tokenId, p.token0, p.token1, p.fee, p.tickLower, p.tickUpper, liquidity, used0, used1);
    }

    function v3Increase(
        Dex dex,
        uint256 tokenId,
        uint256 amount0,
        uint256 amount1,
        uint256 amount0Min,
        uint256 amount1Min
    ) external onlySelf returns (uint256 liquidity, uint256 used0, uint256 used1) {
        (, INonfungiblePositionManager positionManager, ) = _v3(dex);
        require(positionManager.ownerOf(tokenId) == address(this), ForeignPosition(tokenId));

        (, , address token0, address token1, , , , , , , , ) = positionManager.positions(tokenId);
        _requirePair(token0, token1);

        IERC20(token0).forceApprove(address(positionManager), amount0);
        IERC20(token1).forceApprove(address(positionManager), amount1);

        (liquidity, used0, used1) = positionManager.increaseLiquidity(
            INonfungiblePositionManager.IncreaseLiquidityParams({
                tokenId: tokenId,
                amount0Desired: amount0,
                amount1Desired: amount1,
                amount0Min: amount0Min,
                amount1Min: amount1Min,
                deadline: block.timestamp
            })
        );

        IERC20(token0).forceApprove(address(positionManager), 0);
        IERC20(token1).forceApprove(address(positionManager), 0);

        _countSold(token0, used0);
        _countSold(token1, used1);

        emit V3Increased(dex, tokenId, liquidity, used0, used1);
    }

    function v3Decrease(
        Dex dex,
        uint256 tokenId,
        uint256 liquidity,
        uint256 amount0Min,
        uint256 amount1Min
    ) external onlySelf returns (uint256 amount0, uint256 amount1, uint256 fees0, uint256 fees1) {
        (, INonfungiblePositionManager positionManager, ) = _v3(dex);

        (, , address token0, address token1, , , , uint128 total, , , , ) = positionManager.positions(tokenId);
        _requirePair(token0, token1);
        require(liquidity <= total, InsufficientLiquidity(total, liquidity));

        if (liquidity != 0) {
            (amount0, amount1) = positionManager.decreaseLiquidity(
                INonfungiblePositionManager.DecreaseLiquidityParams({
                    tokenId: tokenId,
                    liquidity: liquidity.toUint128(),
                    amount0Min: amount0Min,
                    amount1Min: amount1Min,
                    deadline: block.timestamp
                })
            );
            _countBought(token0, amount0);
            _countBought(token1, amount1);
        }

        (fees0, fees1) = positionManager.collect(
            INonfungiblePositionManager.CollectParams({
                tokenId: tokenId,
                recipient: address(this),
                amount0Max: type(uint128).max,
                amount1Max: type(uint128).max
            })
        );

        fees0 = fees0 > amount0 ? fees0 - amount0 : 0;
        fees1 = fees1 > amount1 ? fees1 - amount1 : 0;

        bool burned = liquidity == total && total != 0;
        if (burned) {
            positionManager.burn(tokenId);
        }

        emit V3Decreased(dex, tokenId, liquidity, amount0, amount1, fees0, fees1, burned);
    }

    function v3Swap(
        Dex dex,
        address tokenIn,
        address tokenOut,
        uint24 fee,
        uint256 amountIn,
        uint256 amountOutMinimum
    ) external onlySelf returns (uint256 amountOut) {
        require(amountIn != 0, ZeroDexAmount());
        (, , IV3SwapRouter router) = _v3(dex);
        (address token0, address token1) = tokenIn < tokenOut ? (tokenIn, tokenOut) : (tokenOut, tokenIn);
        _requireV3Pool(dex, token0, token1, fee);

        uint256 before = IERC20(tokenIn).balanceOf(address(this));
        IERC20(tokenIn).forceApprove(address(router), amountIn);

        amountOut = router.exactInputSingle(
            IV3SwapRouter.ExactInputSingleParams({
                tokenIn: tokenIn,
                tokenOut: tokenOut,
                fee: fee,
                recipient: address(this),
                amountIn: amountIn,
                amountOutMinimum: amountOutMinimum,
                sqrtPriceLimitX96: 0
            })
        );

        IERC20(tokenIn).forceApprove(address(router), 0);
        uint256 spent = before - IERC20(tokenIn).balanceOf(address(this));

        _countSold(tokenIn, spent);
        _countBought(tokenOut, amountOut);

        emit Swapped(dex, tokenIn, tokenOut, spent, amountOut);
    }

    function v4Increase(
        IPoolManager.PoolKey calldata key,
        int24 tickLower,
        int24 tickUpper,
        uint256 liquidity,
        uint256 amount0Max,
        uint256 amount1Max
    ) external onlySelf returns (bytes32 positionId, uint256 amount0, uint256 amount1) {
        require(liquidity != 0, ZeroDexAmount());
        _requireV4Pool(key);

        uint256 fees0;
        uint256 fees1;
        (amount0, amount1, fees0, fees1) = _v4Modify(key, tickLower, tickUpper, liquidity.toInt256(), amount0Max, amount1Max);

        positionId = _positionId(key, tickLower, tickUpper);
        _open(positionId, key, tickLower, tickUpper);
        _store().v4Positions[positionId].liquidity += liquidity;

        _countSold(key.currency0, amount0);
        _countSold(key.currency1, amount1);

        emit V4Modified(positionId, liquidity.toInt256(), amount0, amount1, fees0, fees1);
    }

    function v4Decrease(
        bytes32 positionId,
        uint256 liquidity,
        uint256 amount0Min,
        uint256 amount1Min
    ) external onlySelf returns (uint256 amount0, uint256 amount1) {
        Store storage s = _store();
        V4Position memory position = s.v4Positions[positionId];
        require(position.liquidity != 0, UnknownPosition(positionId));
        require(liquidity <= position.liquidity, InsufficientLiquidity(position.liquidity, liquidity));

        uint256 fees0;
        uint256 fees1;
        (amount0, amount1, fees0, fees1) = _v4Modify(
            position.key,
            position.tickLower,
            position.tickUpper,
            -liquidity.toInt256(),
            amount0Min,
            amount1Min
        );

        _countBought(position.key.currency0, amount0);
        _countBought(position.key.currency1, amount1);

        if (liquidity == position.liquidity) {
            delete s.v4Positions[positionId];
            emit V4PositionClosed(positionId);
        } else {
            s.v4Positions[positionId].liquidity -= liquidity;
        }

        emit V4Modified(positionId, -liquidity.toInt256(), amount0, amount1, fees0, fees1);
    }

    function v4Swap(
        IPoolManager.PoolKey calldata key,
        bool zeroForOne,
        uint256 amountIn,
        uint256 amountOutMinimum
    ) external onlySelf returns (uint256 amountOut) {
        require(amountIn != 0, ZeroDexAmount());
        _requireV4Pool(key);

        bytes memory result = _poolManager().unlock(
            abi.encode(V4Op.Swap, abi.encode(key, zeroForOne, amountIn, amountOutMinimum))
        );

        uint256 spent;
        (spent, amountOut) = abi.decode(result, (uint256, uint256));

        (address tokenIn, address tokenOut) = zeroForOne
            ? (key.currency0, key.currency1)
            : (key.currency1, key.currency0);

        _countSold(tokenIn, spent);
        _countBought(tokenOut, amountOut);

        emit Swapped(Dex.UniswapV4, tokenIn, tokenOut, spent, amountOut);
    }

    function unlockCallback(bytes calldata data) external returns (bytes memory) {
        IPoolManager poolManager = _poolManager();
        require(msg.sender == address(poolManager), NotPoolManager(msg.sender));

        (V4Op op, bytes memory payload) = abi.decode(data, (V4Op, bytes));

        if (op == V4Op.Modify) {
            return _modifyInsideUnlock(poolManager, payload);
        }
        return _swapInsideUnlock(poolManager, payload);
    }

    function _modifyInsideUnlock(IPoolManager poolManager, bytes memory payload) private returns (bytes memory) {
        (
            IPoolManager.PoolKey memory key,
            int24 tickLower,
            int24 tickUpper,
            int256 liquidityDelta,
            uint256 bound0,
            uint256 bound1
        ) = abi.decode(payload, (IPoolManager.PoolKey, int24, int24, int256, uint256, uint256));

        (int256 delta, int256 fees) = poolManager.modifyLiquidity(
            key,
            IPoolManager.ModifyLiquidityParams({
                tickLower: tickLower,
                tickUpper: tickUpper,
                liquidityDelta: liquidityDelta,
                salt: bytes32(0)
            }),
            ""
        );

        (int256 delta0, int256 delta1) = _split(delta);
        _settle(poolManager, key.currency0, delta0);
        _settle(poolManager, key.currency1, delta1);

        return _bounded(delta, fees, liquidityDelta, bound0, bound1);
    }

    function _bounded(
        int256 delta,
        int256 fees,
        int256 liquidityDelta,
        uint256 bound0,
        uint256 bound1
    ) private pure returns (bytes memory) {
        (int256 delta0, int256 delta1) = _split(delta);
        (int256 fees0, int256 fees1) = _split(fees);
        int256 principal0 = delta0 - fees0;
        int256 principal1 = delta1 - fees1;

        uint256 amount0;
        uint256 amount1;
        if (liquidityDelta > 0) {
            amount0 = principal0 < 0 ? uint256(-principal0) : 0;
            amount1 = principal1 < 0 ? uint256(-principal1) : 0;
            require(amount0 <= bound0, AmountExceedsMax(amount0, bound0));
            require(amount1 <= bound1, AmountExceedsMax(amount1, bound1));
        } else {
            amount0 = principal0 > 0 ? uint256(principal0) : 0;
            amount1 = principal1 > 0 ? uint256(principal1) : 0;
            require(amount0 >= bound0, AmountBelowMin(amount0, bound0));
            require(amount1 >= bound1, AmountBelowMin(amount1, bound1));
        }
        return abi.encode(amount0, amount1, uint256(fees0), uint256(fees1));
    }

    function _swapInsideUnlock(IPoolManager poolManager, bytes memory payload) private returns (bytes memory) {
        (IPoolManager.PoolKey memory key, bool zeroForOne, uint256 amountIn, uint256 amountOutMinimum) = abi.decode(
            payload,
            (IPoolManager.PoolKey, bool, uint256, uint256)
        );

        int256 delta = poolManager.swap(
            key,
            IPoolManager.SwapParams({
                zeroForOne: zeroForOne,
                amountSpecified: -amountIn.toInt256(),
                sqrtPriceLimitX96: zeroForOne ? MIN_SQRT_PRICE + 1 : MAX_SQRT_PRICE - 1
            }),
            ""
        );

        (int256 delta0, int256 delta1) = _split(delta);
        _settle(poolManager, key.currency0, delta0);
        _settle(poolManager, key.currency1, delta1);

        (int256 inDelta, int256 outDelta) = zeroForOne ? (delta0, delta1) : (delta1, delta0);
        uint256 spent = inDelta < 0 ? uint256(-inDelta) : 0;
        uint256 amountOut = outDelta > 0 ? uint256(outDelta) : 0;
        require(amountOut >= amountOutMinimum, AmountBelowMin(amountOut, amountOutMinimum));
        return abi.encode(spent, amountOut);
    }

    function _v3(Dex dex) private view returns (IUniswapV3Factory, INonfungiblePositionManager, IV3SwapRouter) {
        Config storage c = _store().config;
        if (dex == Dex.UniswapV3) {
            return (
                IUniswapV3Factory(c.uniV3Factory),
                INonfungiblePositionManager(c.uniV3PositionManager),
                IV3SwapRouter(c.uniV3Router)
            );
        }
        if (dex == Dex.PancakeV3) {
            return (
                IUniswapV3Factory(c.pancakeV3Factory),
                INonfungiblePositionManager(c.pancakeV3PositionManager),
                IV3SwapRouter(c.pancakeV3Router)
            );
        }
        revert NotV3(dex);
    }

    function _countSold(address token, uint256 amount) private {
        Store storage s = _store();
        if (token != s.base || amount == 0) {
            return;
        }
        uint256 sold = s.dexSold + amount;
        require(sold <= s.dexSellCap, DexSellCapExceeded(sold, s.dexSellCap));
        s.dexSold = sold;
    }

    function _countBought(address token, uint256 amount) private {
        Store storage s = _store();
        if (token != s.base || amount == 0) {
            return;
        }
        uint256 sold = s.dexSold;
        s.dexSold = amount >= sold ? 0 : sold - amount;
    }

    function _poolManager() private view returns (IPoolManager) {
        return IPoolManager(_store().config.uniV4PoolManager);
    }

    function _requirePair(address token0, address token1) private view {
        require(isAllowedToken(token0), TokenNotAllowed(token0));
        require(isAllowedToken(token1), TokenNotAllowed(token1));
        require(token0 != token1, SamePair(token0));
        require(token0 < token1, UnsortedPair(token0, token1));
    }

    function _requireV3Pool(Dex dex, address token0, address token1, uint24 fee) private view {
        _requirePair(token0, token1);
        (IUniswapV3Factory factory, , ) = _v3(dex);
        require(factory.getPool(token0, token1, fee) != address(0), PoolNotFound());
    }

    function _requireV4Pool(IPoolManager.PoolKey calldata key) private view {
        require(key.hooks == address(0), HookedPool(key.hooks));
        _requirePair(key.currency0, key.currency1);

        bytes32 poolId = keccak256(abi.encode(key));
        bytes32 slot0 = _poolManager().extsload(keccak256(abi.encodePacked(poolId, POOLS_SLOT)));
        require(uint160(uint256(slot0)) != 0, PoolNotFound());
    }

    function _v4Modify(
        IPoolManager.PoolKey memory key,
        int24 tickLower,
        int24 tickUpper,
        int256 liquidityDelta,
        uint256 bound0,
        uint256 bound1
    ) private returns (uint256 amount0, uint256 amount1, uint256 fees0, uint256 fees1) {
        bytes memory result = _poolManager().unlock(
            abi.encode(V4Op.Modify, abi.encode(key, tickLower, tickUpper, liquidityDelta, bound0, bound1))
        );
        return abi.decode(result, (uint256, uint256, uint256, uint256));
    }

    function _settle(IPoolManager poolManager, address currency, int256 amount) private {
        if (amount < 0) {
            poolManager.sync(currency);
            IERC20(currency).safeTransfer(address(poolManager), uint256(-amount));
            poolManager.settle();
        } else if (amount > 0) {
            poolManager.take(currency, address(this), uint256(amount));
        }
    }

    function _open(bytes32 positionId, IPoolManager.PoolKey calldata key, int24 tickLower, int24 tickUpper) private {
        V4Position storage position = _store().v4Positions[positionId];
        if (position.liquidity != 0) {
            return;
        }
        position.key = key;
        position.tickLower = tickLower;
        position.tickUpper = tickUpper;
        emit V4PositionOpened(positionId, key.currency0, key.currency1, key.fee, key.tickSpacing, tickLower, tickUpper);
    }

    function _positionId(
        IPoolManager.PoolKey memory key,
        int24 tickLower,
        int24 tickUpper
    ) private pure returns (bytes32) {
        return keccak256(abi.encode(key, tickLower, tickUpper));
    }

    function _split(int256 delta) private pure returns (int256 amount0, int256 amount1) {
        amount0 = int256(int128(delta >> 128));
        amount1 = int256(int128(delta));
    }
}

// File: project/contracts/Senate.sol
// SPDX-License: MIT
pragma solidity 0.8.28;



abstract contract Senate is Context {
    struct Node {
        address prev;
        address next;
        uint256 stake;
    }

    struct Proposal {
        address proposer;
        uint256 createdAt;
        uint256 deadline;
        bool executed;
        bool cancelled;
        bytes data;
        string description;
    }

    enum Vote {
        None,
        For,
        Against
    }

    enum ProposalState {
        Open,
        Executed,
        Cancelled,
        Expired
    }

    uint256 public constant MIN_SENATE = 3;
    uint256 public constant MAX_SENATE = 21;
    uint256 public constant LIST_CAP = 4 * MAX_SENATE;
    uint256 public constant MIN_VOTING_PERIOD = 1 days;
    uint256 public constant MAX_VOTING_PERIOD = 30 days;

    uint256 public constant MAX_DESCRIPTION_LENGTH = 255;

    uint256 public senateSize = MIN_SENATE;
    uint256 public votingPeriod = 3 days;
    uint256 public proposalCount;

    mapping(address account => bool) private _registered;
    mapping(address account => bool) private _listed;
    mapping(address account => Node) private _nodes;
    address private _head;
    address private _tail;
    uint256 private _listLength;

    mapping(uint256 id => Proposal) private _proposals;
    mapping(uint256 id => mapping(address voter => Vote)) private _votes;

    event Registered(address indexed account);
    event Ranked(address indexed account, uint256 stake);
    event Unranked(address indexed account);
    event SenateSizeChanged(uint256 oldSize, uint256 newSize);
    event VotingPeriodChanged(uint256 oldPeriod, uint256 newPeriod);
    event ProposalCreated(
        uint256 indexed id,
        address indexed proposer,
        bytes4 indexed selector,
        bytes data,
        string description,
        uint256 deadline
    );
    event Voted(uint256 indexed id, address indexed voter, bool support);
    event ProposalCancelled(uint256 indexed id);

    event ProposalExecuted(
        uint256 indexed id,
        address indexed executor,
        uint256 votesFor,
        uint256 senateSize,
        address[] senators
    );

    error AlreadyRegistered(address account);
    error NotRegistered(address account);
    error NotSenator(address account);
    error NotSenate(address caller);
    error NotProposable(bytes4 selector);
    error InvalidCalldata();
    error DescriptionTooLong(uint256 length, uint256 max);
    error NonexistentProposal(uint256 id);
    error ProposalNotOpen(uint256 id, ProposalState state);
    error AlreadyVoted(uint256 id, address voter);
    error NotProposer(uint256 id, address caller, address proposer);
    error NotPassed(uint256 id, uint256 votesFor, uint256 seats);
    error InvalidSenateSize(uint256 size, uint256 min, uint256 max);
    error InvalidVotingPeriod(uint256 period, uint256 min, uint256 max);
    error SameValue(uint256 value);

    modifier onlySenate() {
        require(_msgSender() == address(this), NotSenate(_msgSender()));
        _;
    }

    function applyForSenate() external {
        _register(_msgSender());
    }

    function refresh(address account) external {
        require(_registered[account], NotRegistered(account));

        _onStakeChanged(account);
    }

    function propose(bytes calldata data, string calldata description) external returns (uint256 id) {
        address sender = _msgSender();
        require(isSenator(sender), NotSenator(sender));
        require(data.length >= 4, InvalidCalldata());
        require(
            bytes(description).length <= MAX_DESCRIPTION_LENGTH,
            DescriptionTooLong(bytes(description).length, MAX_DESCRIPTION_LENGTH)
        );

        bytes4 selector = bytes4(data[:4]);
        require(_isProposable(selector), NotProposable(selector));

        id = ++proposalCount;

        Proposal storage proposal = _proposals[id];
        proposal.proposer = sender;
        proposal.createdAt = block.timestamp;
        proposal.deadline = block.timestamp + votingPeriod;
        proposal.data = data;
        proposal.description = description;

        _votes[id][sender] = Vote.For;

        emit ProposalCreated(id, sender, selector, data, description, proposal.deadline);
        emit Voted(id, sender, true);
    }

    function vote(uint256 id, bool support) external {
        address sender = _msgSender();
        _requireOpen(id);
        require(isSenator(sender), NotSenator(sender));
        require(_votes[id][sender] == Vote.None, AlreadyVoted(id, sender));

        _votes[id][sender] = support ? Vote.For : Vote.Against;

        emit Voted(id, sender, support);
    }

    function cancel(uint256 id) external {
        address sender = _msgSender();
        Proposal storage proposal = _requireProposal(id);
        require(proposal.proposer == sender, NotProposer(id, sender, proposal.proposer));
        ProposalState current = _state(proposal);
        require(
            current == ProposalState.Open || current == ProposalState.Expired,
            ProposalNotOpen(id, current)
        );

        proposal.cancelled = true;

        emit ProposalCancelled(id);
    }

    function execute(uint256 id) external {
        Proposal storage proposal = _requireOpen(id);

        uint256 size = senateSize;
        (uint256 support, address[] memory seats) = _tally(id);
        require(_isPassed(support), NotPassed(id, support, size));

        proposal.executed = true;

        (bool ok, bytes memory result) = address(this).call(proposal.data);
        if (!ok) {
            assembly ("memory-safe") {
                revert(add(result, 32), mload(result))
            }
        }

        _afterExecute(id);

        emit ProposalExecuted(id, _msgSender(), support, size, seats);
    }

    function setSenateSize(uint256 size) external onlySenate {
        require(size >= MIN_SENATE && size <= MAX_SENATE, InvalidSenateSize(size, MIN_SENATE, MAX_SENATE));

        uint256 previous = senateSize;
        require(size != previous, SameValue(size));
        senateSize = size;

        emit SenateSizeChanged(previous, size);
    }

    function setVotingPeriod(uint256 period) external onlySenate {
        require(
            period >= MIN_VOTING_PERIOD && period <= MAX_VOTING_PERIOD,
            InvalidVotingPeriod(period, MIN_VOTING_PERIOD, MAX_VOTING_PERIOD)
        );

        uint256 previous = votingPeriod;
        require(period != previous, SameValue(period));
        votingPeriod = period;

        emit VotingPeriodChanged(previous, period);
    }

    function isRegistered(address account) public view returns (bool) {
        return _registered[account];
    }

    function isListed(address account) public view returns (bool) {
        return _listed[account];
    }

    function listLength() public view returns (uint256) {
        return _listLength;
    }

    function listedStakeOf(address account) public view returns (uint256) {
        return _nodes[account].stake;
    }

    function isSenator(address account) public view returns (bool) {
        if (!_listed[account]) {
            return false;
        }

        address current = _head;
        for (uint256 seat = 0; seat < senateSize && current != address(0); ++seat) {
            if (current == account) {
                return true;
            }
            current = _nodes[current].next;
        }
        return false;
    }

    function senators() external view returns (address[] memory out) {
        uint256 seats = senateSize < _listLength ? senateSize : _listLength;
        out = new address[](seats);

        address current = _head;
        for (uint256 i = 0; i < seats; ++i) {
            out[i] = current;
            current = _nodes[current].next;
        }
    }

    function ranked() external view returns (address[] memory accounts, uint256[] memory stakes) {
        accounts = new address[](_listLength);
        stakes = new uint256[](_listLength);

        address current = _head;
        for (uint256 i = 0; i < _listLength; ++i) {
            accounts[i] = current;
            stakes[i] = _nodes[current].stake;
            current = _nodes[current].next;
        }
    }

    function getProposal(uint256 id) external view returns (Proposal memory) {
        return _requireProposal(id);
    }

    function state(uint256 id) public view returns (ProposalState) {
        return _state(_requireProposal(id));
    }

    function voteOf(uint256 id, address voter) external view returns (Vote) {
        return _votes[id][voter];
    }

    function votesFor(uint256 id) public view returns (uint256 support) {
        (support, ) = _tally(id);
    }

    function _tally(uint256 id) private view returns (uint256 support, address[] memory seats) {
        support = 0;
        seats = new address[](senateSize);

        uint256 seat = 0;
        address current = _head;
        for (; seat < senateSize && current != address(0); ++seat) {
            seats[seat] = current;
            if (_votes[id][current] == Vote.For) {
                ++support;
            }
            current = _nodes[current].next;
        }
        assembly ("memory-safe") {
            mstore(seats, seat)
        }
    }

    function isPassed(uint256 id) external view returns (bool) {
        return _isPassed(votesFor(id));
    }

    function _stakeOf(address account) internal view virtual returns (uint256);

    function _collectCandidacyFee(address payer) internal virtual;

    function _isProposable(bytes4 selector) internal view virtual returns (bool) {
        return selector == this.setSenateSize.selector || selector == this.setVotingPeriod.selector;
    }

    function _afterExecute(uint256 id) internal virtual {}

    function _register(address account) internal {
        require(!_registered[account], AlreadyRegistered(account));

        _registered[account] = true;
        _collectCandidacyFee(account);

        emit Registered(account);

        _onStakeChanged(account);
    }

    function _onStakeChanged(address account) internal {
        if (!_registered[account]) {
            return;
        }

        uint256 stake = _stakeOf(account);

        if (!_listed[account]) {
            if (stake == 0) {
                return;
            }
            if (_listLength == LIST_CAP) {
                address last = _tail;
                if (stake <= _nodes[last].stake) {
                    return;
                }
                _unlink(last);
                emit Unranked(last);
            }
            _link(account, stake, _tail, false);
            emit Ranked(account, stake);
            return;
        }

        if (stake == 0) {
            _unlink(account);
            emit Unranked(account);
            return;
        }

        Node storage node = _nodes[account];
        uint256 previous = node.stake;
        if (stake == previous) {
            return;
        }

        address prev = node.prev;
        address next = node.next;
        if (stake > previous && prev != address(0) && stake > _nodes[prev].stake) {
            _unlink(account);
            _link(account, stake, prev, false);
        } else if (stake < previous && next != address(0) && stake < _nodes[next].stake) {
            _unlink(account);
            _link(account, stake, next, true);
        } else {
            node.stake = stake;
        }

        emit Ranked(account, stake);
    }

    function _link(address account, uint256 stake, address hint, bool aboveEquals) private {
        address above = hint;
        while (above != address(0) && _nodes[above].stake < stake) {
            above = _nodes[above].prev;
        }
        address next = above == address(0) ? _head : _nodes[above].next;
        while (next != address(0) && (_nodes[next].stake > stake || (!aboveEquals && _nodes[next].stake == stake))) {
            above = next;
            next = _nodes[next].next;
        }

        _nodes[account] = Node({prev: above, next: next, stake: stake});

        if (above == address(0)) {
            _head = account;
        } else {
            _nodes[above].next = account;
        }
        if (next == address(0)) {
            _tail = account;
        } else {
            _nodes[next].prev = account;
        }

        _listed[account] = true;
        _listLength += 1;
    }

    function _unlink(address account) private {
        Node memory node = _nodes[account];

        if (node.prev == address(0)) {
            _head = node.next;
        } else {
            _nodes[node.prev].next = node.next;
        }
        if (node.next == address(0)) {
            _tail = node.prev;
        } else {
            _nodes[node.next].prev = node.prev;
        }

        delete _nodes[account];
        _listed[account] = false;
        _listLength -= 1;
    }

    function _isPassed(uint256 support) private view returns (bool) {
        return support * 2 > senateSize;
    }

    function _state(Proposal storage proposal) private view returns (ProposalState) {
        if (proposal.executed) {
            return ProposalState.Executed;
        }
        if (proposal.cancelled) {
            return ProposalState.Cancelled;
        }
        if (block.timestamp > proposal.deadline) {
            return ProposalState.Expired;
        }
        return ProposalState.Open;
    }

    function _requireProposal(uint256 id) private view returns (Proposal storage proposal) {
        proposal = _proposals[id];
        require(proposal.proposer != address(0), NonexistentProposal(id));
    }

    function _requireOpen(uint256 id) private view returns (Proposal storage proposal) {
        proposal = _requireProposal(id);
        ProposalState current = _state(proposal);
        require(current == ProposalState.Open, ProposalNotOpen(id, current));
    }
}

// File: project/contracts/DexTreasury.sol
// SPDX-License: MIT
pragma solidity 0.8.28;








abstract contract DexTreasury is Senate, DexBase, IERC721Receiver, IUnlockCallback {
    address private immutable _module;

    error NoModule(address module);

    constructor(address module, address base, uint256 dexSellCap_, Config memory config) {
        require(module.code.length != 0, NoModule(module));
        _module = module;

        _delegate(abi.encodeCall(DexModule.init, (base, dexSellCap_, config)));
    }

    function v3Mint(V3MintParams calldata) external onlySenate returns (uint256, uint256) {
        _forward();
    }

    function v3Increase(
        Dex,
        uint256,
        uint256,
        uint256,
        uint256,
        uint256
    ) external onlySenate returns (uint256, uint256, uint256) {
        _forward();
    }

    function v3Decrease(
        Dex,
        uint256,
        uint256,
        uint256,
        uint256
    ) external onlySenate returns (uint256, uint256, uint256, uint256) {
        _forward();
    }

    function v3Swap(
        Dex,
        address,
        address,
        uint24,
        uint256,
        uint256
    ) external onlySenate returns (uint256) {
        _forward();
    }

    function v4Increase(
        IPoolManager.PoolKey calldata,
        int24,
        int24,
        uint256,
        uint256,
        uint256
    ) external onlySenate returns (bytes32, uint256, uint256) {
        _forward();
    }

    function v4Decrease(
        bytes32,
        uint256,
        uint256,
        uint256
    ) external onlySenate returns (uint256, uint256) {
        _forward();
    }

    function v4Swap(
        IPoolManager.PoolKey calldata,
        bool,
        uint256,
        uint256
    ) external onlySenate returns (uint256) {
        _forward();
    }

    function unlockCallback(bytes calldata) external returns (bytes memory) {
        _forward();
    }

    function onERC721Received(address, address, uint256, bytes calldata) external pure returns (bytes4) {
        return IERC721Receiver.onERC721Received.selector;
    }

    function dexModule() external view returns (address) {
        return _module;
    }

    function dexSellCap() external view returns (uint256) {
        return _store().dexSellCap;
    }

    function dexSold() external view returns (uint256) {
        return _store().dexSold;
    }

    function dexSellLeft() external view returns (uint256) {
        Store storage s = _store();
        return s.dexSellCap > s.dexSold ? s.dexSellCap - s.dexSold : 0;
    }

    function v4PositionOf(bytes32 positionId) external view returns (V4Position memory) {
        return _store().v4Positions[positionId];
    }

    function _isProposable(bytes4 selector) internal view virtual override returns (bool) {
        return
            selector == this.v3Mint.selector ||
            selector == this.v3Increase.selector ||
            selector == this.v3Decrease.selector ||
            selector == this.v3Swap.selector ||
            selector == this.v4Increase.selector ||
            selector == this.v4Decrease.selector ||
            selector == this.v4Swap.selector ||
            super._isProposable(selector);
    }

    function _forward() private {
        address module = _module;

        assembly {
            calldatacopy(0, 0, calldatasize())
            let ok := delegatecall(gas(), module, 0, calldatasize(), 0, 0)
            returndatacopy(0, 0, returndatasize())
            switch ok
            case 0 {
                revert(0, returndatasize())
            }
            default {
                return(0, returndatasize())
            }
        }
    }

    function _delegate(bytes memory data) private {
        (bool ok, bytes memory result) = _module.delegatecall(data);
        if (!ok) {
            assembly ("memory-safe") {
                revert(add(result, 32), mload(result))
            }
        }
    }
}

// File: project/contracts/OperatorLockable.sol
// SPDX-License: MIT
pragma solidity 0.8.28;



abstract contract OperatorLockable is Context {
    mapping(address owner => mapping(address operator => bool approved)) private _approvals;

    mapping(uint256 id => address lockedFor) private _lockedFor;

    mapping(uint256 id => uint256 till) private _lockedTill;

    event OperatorApproved(address indexed owner, address indexed operator);

    event OperatorApproveRevoked(address indexed owner, address indexed operator);

    event Locked(uint256 indexed id, address indexed lockedFor, uint256 till);

    event Unlocked(uint256 indexed id);

    error NotApproved(address owner, address operator);

    error AlreadyLocked(uint256 id);

    error LockTillInPast();

    error NonexistentId(uint256 id);

    error OperatorNotPermitted(address operator);

    function approveOperator(address operator) public virtual {
        _requireOperatorPermitted(operator);

        _changeApprove(_msgSender(), operator, true);
    }

    function revokeOperatorApprove(address owner, address operator) public virtual {
        address sender = _msgSender();
        require(sender == owner || sender == operator, NotApproved(owner, operator));

        _changeApprove(owner, operator, false);
    }

    function isApprovedForAll(address owner, address operator) public view virtual returns (bool) {
        return _isApprovedForAll(owner, operator);
    }

    function lock(uint256 id) public virtual {
        lock(id, type(uint256).max);
    }

    function lock(uint256 id, uint256 lockTill) public virtual {
        address operator = _msgSender();
        address owner = _ownerOf(id);

        require(owner != address(0), NonexistentId(id));
        require(lockTill > block.timestamp, LockTillInPast());

        _requireLockAllowed(id, lockTill);

        _requireAllowance(owner, operator);
        _requireRelockAllowed(id, owner);

        _lock(id, owner, lockTill);
    }

    function unlock(uint256 id) public virtual {
        address lockedFor = _lockedForOf(id);
        if (lockedFor != address(0)) {
            _requireAllowance(lockedFor, _msgSender());
        }

        _unlock(id);
    }

    function isLocked(uint256 id) public view virtual returns (bool) {
        return _isLocked(id);
    }

    function lockTillOf(uint256 id) public view virtual returns (uint256) {
        return _lockedTillOf(id);
    }

    function lockedForOf(uint256 id) public view virtual returns (address) {
        return _lockedForOf(id);
    }

    function _isApprovedForAll(address owner, address operator) internal view virtual returns (bool) {
        return owner == operator || _approvals[owner][operator];
    }

    function _ownerOf(uint256 id) internal view virtual returns (address);

    function _lockedForOf(uint256 id) internal view virtual returns (address) {
        if (_isLocked(id)) {
            return _lockedFor[id];
        }

        return address(0);
    }

    function _lockedTillOf(uint256 id) internal view virtual returns (uint256) {
        return _lockedTill[id];
    }

    function _isLocked(uint256 id) internal view virtual returns (bool) {
        return _lockedTillOf(id) > block.timestamp;
    }

    function _operatorPermitted(address operator) internal view virtual returns (bool) {
        return operator != address(0);
    }

    function _requireAllowance(address owner, address operator) internal view virtual {
        if (owner == operator) {
            return;
        }
        _requireOperatorPermitted(operator);
        require(_isApprovedForAll(owner, operator), NotApproved(owner, operator));
    }

    function _requireRelockAllowed(uint256 id, address owner) internal view virtual {
        address beneficiary = _lockedForOf(id);
        require(beneficiary == address(0) || beneficiary == owner, AlreadyLocked(id));
    }

    function _requireOperatorPermitted(address operator) internal view virtual {
        require(_operatorPermitted(operator), OperatorNotPermitted(operator));
    }

    function _requireLockAllowed(uint256 id, uint256 till) internal view virtual {}

    function _lock(uint256 id, address lockedFor, uint256 lockedTill) internal virtual {
        _lockedFor[id] = lockedFor;
        _lockedTill[id] = lockedTill;

        emit Locked(id, lockedFor, lockedTill);
    }

    function _unlock(uint256 id) internal virtual {
        if (_lockedFor[id] == address(0)) {
            return;
        }
        delete _lockedFor[id];
        delete _lockedTill[id];

        emit Unlocked(id);
    }

    function _changeApprove(address owner, address operator, bool approved) internal virtual {
        _approvals[owner][operator] = approved;

        if (approved) {
            emit OperatorApproved(owner, operator);
        } else {
            emit OperatorApproveRevoked(owner, operator);
        }
    }
}

// File: project/contracts/interfaces/IFreezeHook.sol
// SPDX-License: MIT
pragma solidity 0.8.28;

/**
 * @dev Receiver of freezing notifications from a {Freezer}.
 */
interface IFreezeHook {
    /**
     * @dev Called by the freezer after each deposit is recorded. A revert here reverts
     * the deposit, so implementations must decline quietly instead of reverting.
     * `firstFreezeAt` is the depositor's first-ever deposit time.
     */
    function onFreeze(address owner, address referrer, uint256 amount, uint256 firstFreezeAt) external;
}

// File: project/contracts/interfaces/ITokenSource.sol
// SPDX-License: MIT
pragma solidity 0.8.28;



/**
 * @dev A contract whose accounting is denominated in a single primary ERC20 token.
 */
interface ITokenSource {
    /**
     * @dev Returns the primary token this contract operates on.
     */
    function token() external view returns (IERC20);
}

// File: project/contracts/Freezer.sol
// SPDX-License: MIT
pragma solidity 0.8.28;










contract Freezer is OperatorLockable, DexTreasury, ITokenSource {
    using SafeERC20 for IERC20;
    using SafeERC20 for IERC20Metadata;

    struct Frost {
        uint256 amount;
        address owner;
        uint8 tier;
        uint256 frozenAt;
        uint256 ownedAt;
    }

    struct Account {
        uint256 accruedNum;
        uint256 lastAccrualAt;
        uint256 lastClaimAt;
        uint256 firstFreezeAt;
        uint256 frostCount;
    }

    struct AccountView {
        uint256 accruedNum;
        uint256 lastAccrualAt;
        uint256 lastClaimAt;
        uint256 firstFreezeAt;
        uint256 frostCount;
        uint256 frozenTotal;
    }

    struct TierInfo {
        uint8 tier;
        uint256 term;
        uint256 weight;
    }

    struct FrostView {
        uint256 id;
        address owner;
        uint8 tier;
        uint256 amount;
        uint256 frozenAt;
        uint256 ownedAt;
        uint256 unfreezeAt;
        uint256 lockedTill;
        address lockedFor;
    }

    uint256 public constant MAX_FROSTS = 100;
    uint256 public constant CLAIM_COOLDOWN = 1 days;

    uint256 public constant DENOM = 3650 days;
    uint256 public constant YEAR = 365 days;
    uint8 public constant TIERS = 3;

    IERC20Metadata private immutable _token;

    uint256 public immutable candidacyFee;

    uint256 public nextFrostId = 1;
    uint256 public totalFrozen;
    uint256 public activeFrosts;
    IFreezeHook private immutable _freezeHook;
    address private immutable _freezerMarket;

    mapping(uint8 tier => uint256) public totalFrozenIn;
    mapping(uint8 tier => uint256) public activeFrostsIn;
    mapping(address owner => Account) private _accounts;
    mapping(address owner => mapping(uint8 tier => uint256)) private _tierTotal;
    mapping(uint256 frostId => Frost) private _frosts;

    event CandidacyFeeChanged(uint256 oldFee, uint256 newFee);
    event FrostCreated(uint256 indexed id, address indexed owner);
    event FrostChanged(uint256 indexed id);
    event FrostRemoved(uint256 indexed id, address indexed owner);
    event Frozen(uint256 indexed id, address indexed owner, uint8 tier, uint256 amount);
    event Unfrozen(uint256 indexed id, address indexed owner, uint8 tier, uint256 amount, uint256 left);
    event Merged(uint256 indexed id, uint256 indexed intoId, address indexed owner, uint8 tier);

    event Upgraded(uint256 indexed id, address indexed owner, uint8 fromTier, uint8 toTier, uint256 amount, uint256 frozenAt);
    event Transferred(
        uint256 indexed id,
        uint256 indexed remainderId,
        address indexed from,
        address to,
        uint8 tier,
        uint256 amount,
        uint256 frozenAt,
        uint256 lockedTill
    );
    event Returned(uint256 indexed id, address indexed from, address indexed to, uint8 tier, uint256 amount);
    event Claimed(address indexed owner, uint256 claimAmount);

    error InvalidTier(uint8 tier);
    error ZeroAmount();
    error ZeroAddress();
    error InvalidReceiver(address to);
    error NonexistentFrost(uint256 id);
    error IncorrectOwner(uint256 id, address owner, address expected);
    error FrostLocked(uint256 id, uint256 lockedTill);
    error FrostNotLocked(uint256 id);
    error StillFrozen(uint256 id, uint256 unfreezeAt);
    error InsufficientFrost(uint256 id, uint256 balance, uint256 needed);
    error TooManyFrosts(address owner, uint256 max);
    error TierMismatch(uint256 id, uint8 tier, uint8 expected);
    error NotAnUpgrade(uint256 id, uint8 tier, uint8 newTier);
    error InvalidListLength(uint256 length, uint256 minimum);
    error ClaimTooEarly(address owner, uint256 availableAt);
    error NothingToClaim(address owner);
    error RewardsDepleted();
    error AddressWithoutCode(address address_);
    error TreasuryBelowFrozen(uint256 balance, uint256 frozen);
    error OnlyMarketAccess();

    constructor(
        IERC20Metadata token_,
        uint256 dexSellCap_,
        address freezeHook_,
        address freezerMarket_,
        address dexModule_,
        Config memory dex
    ) DexTreasury(dexModule_, address(token_), dexSellCap_, dex) {
        require(address(token_) != address(0) && freezerMarket_ != address(0), ZeroAddress());
        require(freezeHook_ == address(0) || freezeHook_.code.length != 0, AddressWithoutCode(freezeHook_));
        require(freezerMarket_.code.length != 0, AddressWithoutCode(freezerMarket_));

        _token = token_;
        _freezeHook = IFreezeHook(freezeHook_);
        _freezerMarket = freezerMarket_;
        candidacyFee = 100 * 10 ** token_.decimals();

        emit CandidacyFeeChanged(0, candidacyFee);
    }

    function freeze(uint8 tier, uint256 amount, address referrer) external returns (uint256 id) {
        require(tier < TIERS, InvalidTier(tier));
        require(amount != 0, ZeroAmount());

        address sender = _msgSender();
        _requireSlot(sender);

        _token.safeTransferFrom(sender, address(this), amount);

        id = _freeze(sender, tier, amount);
        _notifyFreezeHook(sender, referrer, amount);
    }

    function unfreeze(uint256[] calldata ids) external returns (uint256 released) {
        require(ids.length != 0, InvalidListLength(ids.length, 1));

        released = 0;

        address sender = _msgSender();
        _settle(sender);

        for (uint256 i = 0; i < ids.length; ++i) {
            uint256 id = ids[i];
            Frost memory frost = _requireFrostOf(sender, id);

            _requireFree(id);

            uint256 unfreezeAt = _unfreezeAt(frost);
            require(unfreezeAt <= block.timestamp, StillFrozen(id, unfreezeAt));

            released += frost.amount;

            _tierTotal[sender][frost.tier] -= frost.amount;
            totalFrozenIn[frost.tier] -= frost.amount;
            _destroy(sender, id);

            emit Unfrozen(id, sender, frost.tier, frost.amount, 0);
        }

        totalFrozen -= released;
        _onStakeChanged(sender);

        _token.safeTransfer(sender, released);
    }

    function unfreezeOne(uint256 id, uint256 amount) external {
        require(amount != 0, ZeroAmount());

        address sender = _msgSender();
        Frost memory frost = _requireFrostOf(sender, id);

        _requireFree(id);
        require(amount <= frost.amount, InsufficientFrost(id, frost.amount, amount));

        uint256 unfreezeAt = _unfreezeAt(frost);
        require(unfreezeAt <= block.timestamp, StillFrozen(id, unfreezeAt));

        _settle(sender);

        uint256 left = frost.amount - amount;
        if (left == 0) {
            _destroy(sender, id);
        } else {
            _frosts[id].amount = left;
            emit FrostChanged(id);
        }

        _tierTotal[sender][frost.tier] -= amount;
        totalFrozen -= amount;
        totalFrozenIn[frost.tier] -= amount;
        _onStakeChanged(sender);

        _token.safeTransfer(sender, amount);

        emit Unfrozen(id, sender, frost.tier, amount, left);
    }

    function merge(uint256[] calldata ids) external returns (uint256 newId) {
        require(ids.length >= 2, InvalidListLength(ids.length, 2));

        address sender = _msgSender();
        _settle(sender);

        uint8 tier = _requireFrostOf(sender, ids[0]).tier;
        uint256 mergedAmount;
        uint256 mergedFrozenAt;

        for (uint256 i = 0; i < ids.length; ++i) {
            uint256 id = ids[i];
            Frost memory frost = _requireFrostOf(sender, id);

            _requireFree(id);
            require(frost.tier == tier, TierMismatch(id, frost.tier, tier));

            mergedAmount += frost.amount;
            if (frost.frozenAt > mergedFrozenAt) {
                mergedFrozenAt = frost.frozenAt;
            }

            _destroy(sender, id);
        }

        newId = _create(sender, tier, mergedAmount, mergedFrozenAt, block.timestamp);

        for (uint256 i = 0; i < ids.length; ++i) {
            emit Merged(ids[i], newId, sender, tier);
        }
    }

    function upgrade(uint256 id, uint8 newTier) external {
        require(newTier < TIERS, InvalidTier(newTier));

        address sender = _msgSender();
        Frost memory frost = _requireFrostOf(sender, id);
        require(newTier > frost.tier, NotAnUpgrade(id, frost.tier, newTier));

        _requireFree(id);

        _settle(sender);

        _tierTotal[sender][frost.tier] -= frost.amount;
        _tierTotal[sender][newTier] += frost.amount;
        totalFrozenIn[frost.tier] -= frost.amount;
        totalFrozenIn[newTier] += frost.amount;
        activeFrostsIn[frost.tier] -= 1;
        activeFrostsIn[newTier] += 1;

        _frosts[id].tier = newTier;
        _frosts[id].frozenAt = block.timestamp;
        _frosts[id].ownedAt = block.timestamp;

        _onStakeChanged(sender);

        emit Upgraded(id, sender, frost.tier, newTier, frost.amount, block.timestamp);
        emit FrostChanged(id);
    }

    function claim() external {
        address sender = _msgSender();

        uint256 availableAt = _accounts[sender].lastClaimAt + CLAIM_COOLDOWN;
        require(block.timestamp >= availableAt, ClaimTooEarly(sender, availableAt));
        require(_pending(sender) != 0, NothingToClaim(sender));

        _settle(sender);

        Account storage account = _accounts[sender];
        uint256 accrued = account.accruedNum / DENOM;
        uint256 available = availableRewards();
        uint256 claimAmount = accrued < available ? accrued : available;
        require(claimAmount != 0, RewardsDepleted());

        account.accruedNum -= claimAmount * DENOM;
        account.lastClaimAt = block.timestamp;

        _token.safeTransfer(sender, claimAmount);

        emit Claimed(sender, claimAmount);
    }

    function lock(uint256 id, uint256 lockTill) public override {
        super.lock(id, lockTill);

        emit FrostChanged(id);
    }

    function unlock(uint256 id) public override {
        bool wasLocked = isLocked(id);

        super.unlock(id);

        if (wasLocked) {
            emit FrostChanged(id);
        }
    }

    function transferPart(
        address from,
        uint256 id,
        uint256 amount,
        address to
    ) external returns (uint256 remainderId) {
        require(_msgSender() == _freezerMarket, OnlyMarketAccess());
        require(to != address(0) && to != address(this) && to != from, InvalidReceiver(to));
        require(amount != 0, ZeroAmount());

        Frost memory frost = _requireFrostOf(from, id);
        require(amount <= frost.amount, InsufficientFrost(id, frost.amount, amount));

        address lockedFor = lockedForOf(id);
        require(lockedFor == address(0) || lockedFor == from, FrostLocked(id, lockTillOf(id)));

        _requireAllowance(from, _msgSender());
        _requireSlot(to);

        remainderId = _move(id, frost, amount, to);

        emit Transferred(id, remainderId, from, to, frost.tier, amount, frost.frozenAt, lockTillOf(id));
    }

    function returnLocked(uint256 id) external {
        require(_msgSender() == _freezerMarket, OnlyMarketAccess());
        address to = lockedForOf(id);
        require(to != address(0), FrostNotLocked(id));

        _requireAllowance(to, _msgSender());

        Frost memory frost = _requireFrost(id);

        require(to != frost.owner, InvalidReceiver(to));

        _requireSlot(to);

        _move(id, frost, frost.amount, to);
        _unlock(id);

        emit Returned(id, frost.owner, to, frost.tier, frost.amount);
    }

    function token() public view override returns (IERC20) {
        return _token;
    }

    function freezerMarket() external view returns (address) {
        return _freezerMarket;
    }

    function freezeHook() external view returns (address) {
        return address(_freezeHook);
    }

    function getAccount(address owner) external view returns (AccountView memory) {
        Account memory account = _accounts[owner];

        return AccountView({
            accruedNum: account.accruedNum,
            lastAccrualAt: account.lastAccrualAt,
            lastClaimAt: account.lastClaimAt,
            firstFreezeAt: account.firstFreezeAt,
            frostCount: account.frostCount,
            frozenTotal: frozenOf(owner)
        });
    }

    function frozenOf(address owner) public view returns (uint256 total) {
        total = 0;
        for (uint8 tier = 0; tier < TIERS; ++tier) {
            total += _tierTotal[owner][tier];
        }
    }

    function frozenByTierOf(address owner) external view returns (uint256[] memory out) {
        out = new uint256[](TIERS);
        for (uint8 tier = 0; tier < TIERS; ++tier) {
            out[tier] = _tierTotal[owner][tier];
        }
    }

    function pendingOf(address owner) external view returns (uint256) {
        return _pending(owner);
    }

    function tierTotalOf(address owner, uint8 tier) external view returns (uint256) {
        return _tierTotal[owner][tier];
    }

    function tiers() external pure returns (TierInfo[] memory out) {
        out = new TierInfo[](TIERS);
        for (uint8 tier = 0; tier < TIERS; ++tier) {
            out[tier] = TierInfo({tier: tier, term: _term(tier), weight: _weight(tier)});
        }
    }

    function totalFrozenByTier() external view returns (uint256[] memory out) {
        out = new uint256[](TIERS);
        for (uint8 tier = 0; tier < TIERS; ++tier) {
            out[tier] = totalFrozenIn[tier];
        }
    }

    function activeFrostsByTier() external view returns (uint256[] memory out) {
        out = new uint256[](TIERS);
        for (uint8 tier = 0; tier < TIERS; ++tier) {
            out[tier] = activeFrostsIn[tier];
        }
    }

    function unfreezeAtOf(uint256 id) external view returns (uint256) {
        Frost memory frost = _frosts[id];
        return frost.owner == address(0) ? 0 : _unfreezeAt(frost);
    }

    function getFrost(uint256 id) external view returns (FrostView memory) {
        return _frostView(id);
    }

    function getFrosts(uint256[] calldata ids) external view returns (FrostView[] memory out) {
        out = new FrostView[](ids.length);
        for (uint256 i = 0; i < ids.length; ++i) {
            out[i] = _frostView(ids[i]);
        }
    }

    function availableRewards() public view returns (uint256) {
        uint256 balance = _token.balanceOf(address(this));
        return balance > totalFrozen ? balance - totalFrozen : 0;
    }

    function isApprovedForAll(address owner, address operator) public view override returns (bool) {
        return _operatorPermitted(operator) && super.isApprovedForAll(owner, operator);
    }

    function _freeze(address owner, uint8 tier, uint256 amount) private returns (uint256 id) {
        _settle(owner);

        Account storage account = _accounts[owner];
        if (account.firstFreezeAt == 0) {
            account.firstFreezeAt = block.timestamp;
        }

        id = _create(owner, tier, amount, block.timestamp, block.timestamp);

        _tierTotal[owner][tier] += amount;
        totalFrozen += amount;
        totalFrozenIn[tier] += amount;
        _onStakeChanged(owner);

        emit Frozen(id, owner, tier, amount);
    }

    function _move(uint256 id, Frost memory frost, uint256 amount, address to) private returns (uint256 remainderId) {
        remainderId = 0;

        _settle(frost.owner);
        _settle(to);

        _tierTotal[frost.owner][frost.tier] -= amount;
        _tierTotal[to][frost.tier] += amount;
        _onStakeChanged(frost.owner);
        _onStakeChanged(to);

        _frosts[id].owner = to;
        _frosts[id].ownedAt = block.timestamp;
        _accounts[frost.owner].frostCount -= 1;
        _accounts[to].frostCount += 1;

        if (amount != frost.amount) {
            _frosts[id].amount = amount;
            remainderId = _create(frost.owner, frost.tier, frost.amount - amount, frost.frozenAt, frost.ownedAt);
        }

        emit FrostChanged(id);
    }

    function _create(
        address owner,
        uint8 tier,
        uint256 amount,
        uint256 frozenAt,
        uint256 ownedAt
    ) private returns (uint256 id) {
        id = nextFrostId++;
        _frosts[id] = Frost({amount: amount, owner: owner, tier: tier, frozenAt: frozenAt, ownedAt: ownedAt});
        _accounts[owner].frostCount += 1;
        activeFrosts += 1;
        activeFrostsIn[tier] += 1;

        emit FrostCreated(id, owner);
    }

    function _destroy(address owner, uint256 id) private {
        uint8 tier = _frosts[id].tier;

        delete _frosts[id];
        _accounts[owner].frostCount -= 1;
        activeFrosts -= 1;
        activeFrostsIn[tier] -= 1;

        _unlock(id);

        emit FrostRemoved(id, owner);
    }

    function _settle(address owner) private {
        Account storage account = _accounts[owner];
        uint256 earned = _accruedNumSince(owner, account.lastAccrualAt);
        if (earned != 0) {
            account.accruedNum += earned;
        }
        account.lastAccrualAt = block.timestamp;
    }

    function _notifyFreezeHook(address owner, address referrer, uint256 amount) private {
        IFreezeHook hook = _freezeHook;
        if (address(hook) != address(0)) {
            hook.onFreeze(owner, referrer, amount, _accounts[owner].firstFreezeAt);
        }
    }

    function _requireSlot(address owner) private view {
        require(_accounts[owner].frostCount < MAX_FROSTS, TooManyFrosts(owner, MAX_FROSTS));
    }

    function _requireFrost(uint256 id) private view returns (Frost memory frost) {
        frost = _frosts[id];
        require(frost.owner != address(0), NonexistentFrost(id));
    }

    function _requireFrostOf(address owner, uint256 id) private view returns (Frost memory frost) {
        frost = _requireFrost(id);
        require(frost.owner == owner, IncorrectOwner(id, frost.owner, owner));
    }

    function _requireFree(uint256 id) private view {
        require(!isLocked(id), FrostLocked(id, lockTillOf(id)));
    }

    function _accruedNumSince(address owner, uint256 since) private view returns (uint256) {
        if (since == 0 || since >= block.timestamp) {
            return 0;
        }

        uint256 elapsed = block.timestamp - since;
        uint256 weighted;
        for (uint8 tier = 0; tier < TIERS; ++tier) {
            uint256 total = _tierTotal[owner][tier];
            if (total != 0) {
                weighted += total * _weight(tier);
            }
        }
        return weighted * elapsed;
    }

    function _pending(address owner) private view returns (uint256) {
        Account storage account = _accounts[owner];
        return (account.accruedNum + _accruedNumSince(owner, account.lastAccrualAt)) / DENOM;
    }

    function _frostView(uint256 id) private view returns (FrostView memory out) {
        Frost memory frost = _frosts[id];
        if (frost.owner == address(0)) {
            return out;
        }

        out = FrostView({
            id: id,
            owner: frost.owner,
            tier: frost.tier,
            amount: frost.amount,
            frozenAt: frost.frozenAt,
            ownedAt: frost.ownedAt,
            unfreezeAt: _unfreezeAt(frost),
            lockedTill: lockTillOf(id),
            lockedFor: lockedForOf(id)
        });
    }

    function _ownerOf(uint256 id) internal view override returns (address) {
        return _frosts[id].owner;
    }

    function _operatorPermitted(address operator) internal view override returns (bool) {
        return operator == _freezerMarket;
    }

    function _requireAllowance(address owner, address operator) internal view override {
        _requireOperatorPermitted(operator);
        require(isApprovedForAll(owner, operator), NotApproved(owner, operator));
    }

    function _stakeOf(address account) internal view override returns (uint256) {
        return frozenOf(account);
    }

    function _collectCandidacyFee(address payer) internal override {
        _token.safeTransferFrom(payer, address(this), candidacyFee);
    }

    function _afterExecute(uint256) internal view override {
        uint256 balance = _token.balanceOf(address(this));
        require(balance >= totalFrozen, TreasuryBelowFrozen(balance, totalFrozen));
    }

    function _unfreezeAt(Frost memory frost) private pure returns (uint256) {
        return frost.frozenAt + _term(frost.tier);
    }

    function _term(uint8 tier) private pure returns (uint256) {
        return (uint256(tier) * 2 + 1) * YEAR;
    }

    function _weight(uint8 tier) private pure returns (uint256) {
        return uint256(tier) + 1;
    }
}

